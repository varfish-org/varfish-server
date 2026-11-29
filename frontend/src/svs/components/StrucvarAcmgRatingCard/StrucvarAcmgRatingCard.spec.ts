import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, test, vi } from 'vitest'

import { AcmgRating$Api } from '@/svs/api/strucvarClient'
import { strucvarFromResultRow } from '@/svs/lib/strucvar'
import { useSvAcmgRatingStore } from '@/svs/stores/svAcmgRating'

import StrucvarAcmgRatingCard from './StrucvarAcmgRatingCard.vue'

const cnvStrucvar = strucvarFromResultRow({
  release: 'GRCh38',
  chromosome: 'chr7',
  chromosome2: 'chr7',
  start: 10000,
  end: 50000,
  sv_type: 'CNV',
})

const vuetifyStubs = {
  'v-skeleton-loader': { template: '<div />' },
  'v-card': { template: '<div><slot /></div>' },
  'v-card-title': { template: '<div><slot /></div>' },
  'v-card-subtitle': { template: '<div><slot /></div>' },
  'v-card-text': { template: '<div><slot /></div>' },
  'v-row': { template: '<div><slot /></div>' },
  'v-col': { template: '<div><slot /></div>' },
  'v-sheet': { template: '<div><slot /></div>' },
  'v-chip': { template: '<div><slot /></div>' },
  'v-responsive': { template: '<div><slot /></div>' },
  'v-icon': { template: '<span />' },
  'v-btn': { template: '<button><slot /></button>' },
  'v-text-field': {
    props: ['modelValue'],
    emits: ['update:modelValue', 'change'],
    template:
      '<input :value="modelValue" @input="$emit(\'update:modelValue\', $event.target.value)" @change="$emit(\'change\', $event)" />',
  },
}

describe('StrucvarAcmgRatingCard with CNV variants', () => {
  let savedRatings: AcmgRating$Api[]
  let requests: Array<{ method: string; url: string }>

  beforeEach(() => {
    savedRatings = []
    requests = []

    const fetchMock = vi.fn(async (url: string, init?: RequestInit) => {
      const method = init?.method ?? 'GET'
      requests.push({ method, url })

      if (method === 'GET') {
        return new Response(
          JSON.stringify({
            next: null,
            previous: null,
            results: savedRatings,
          }),
          { status: 200, headers: { 'Content-Type': 'application/json' } },
        )
      }

      if (method === 'POST') {
        const body = JSON.parse(init?.body as string) as AcmgRating$Api
        const created: AcmgRating$Api = {
          ...body,
          sodar_uuid: `rating-${savedRatings.length + 1}`,
        }
        savedRatings.unshift(created)
        return new Response(JSON.stringify(created), {
          status: 201,
          headers: { 'Content-Type': 'application/json' },
        })
      }

      if (method === 'PATCH') {
        const body = JSON.parse(init?.body as string) as AcmgRating$Api
        const uuid = url.split('/').filter(Boolean).pop()!
        const existing = savedRatings.find((r) => r.sodar_uuid === uuid)!
        const updated: AcmgRating$Api = {
          ...existing,
          ...body,
          sodar_uuid: uuid,
        }
        savedRatings = savedRatings.map((r) =>
          r.sodar_uuid === uuid ? updated : r,
        )
        return new Response(JSON.stringify(updated), {
          status: 200,
          headers: { 'Content-Type': 'application/json' },
        })
      }

      return new Response(null, { status: 404 })
    })

    vi.stubGlobal('fetch', fetchMock)
  })

  afterEach(() => {
    vi.unstubAllGlobals()
  })

  const mountCard = (pinia: ReturnType<typeof createPinia>) =>
    mount(StrucvarAcmgRatingCard, {
      props: {
        projectUuid: 'project-1',
        caseUuid: 'case-1',
        strucvar: cnvStrucvar,
        resultRowUuid: 'row-1',
      },
      global: {
        plugins: [pinia],
        stubs: vuetifyStubs,
      },
    })

  const saveButton = (wrapper: ReturnType<typeof mountCard>) =>
    wrapper
      .findAll('button')
      .find((btn) => btn.text().includes('Save to Server'))!

  test('saves via POST, reloads, and updates via PATCH while displaying the current override', async () => {
    // 1. Initial mount and save override 5 -> sends POST
    const pinia1 = createPinia()
    setActivePinia(pinia1)
    const wrapper1 = mountCard(pinia1)
    await flushPromises()

    await wrapper1.find('input').setValue('5')
    await saveButton(wrapper1).trigger('click')
    await flushPromises()

    expect(wrapper1.text()).toContain('in sync with server')
    expect(wrapper1.find('.text-h4').text()).toBe('5')
    wrapper1.unmount()

    // 2. Reload with fresh Pinia store -> loads override 5 from server
    const pinia2 = createPinia()
    setActivePinia(pinia2)
    const wrapper2 = mountCard(pinia2)
    await flushPromises()

    expect(useSvAcmgRatingStore(pinia2).acmgRating?.classOverride).toBe(5)
    expect(wrapper2.text()).toContain('in sync with server')
    expect(wrapper2.find('.text-h4').text()).toBe('5')

    // 3. Change override to 4 and save -> sends PATCH, not a second POST
    await wrapper2.find('input').setValue('4')
    await saveButton(wrapper2).trigger('click')
    await flushPromises()

    expect(wrapper2.text()).toContain('in sync with server')
    expect(wrapper2.find('.text-h4').text()).toBe('4')
    wrapper2.unmount()

    const writeMethods = requests
      .filter((r) => r.method === 'POST' || r.method === 'PATCH')
      .map((r) => r.method)
    expect(writeMethods).toEqual(['POST', 'PATCH'])
    expect(savedRatings).toHaveLength(1)
    expect(savedRatings[0].sv_type).toBe('CNV')
    expect(savedRatings[0].class_override).toBe(4)
  })
})
