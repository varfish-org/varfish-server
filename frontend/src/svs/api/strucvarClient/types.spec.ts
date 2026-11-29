import { describe, expect, test } from 'vitest'

import { strucvarFromResultRow } from '@/svs/lib/strucvar'

import { AcmgRating, AcmgRating$Api, strucvarEqual } from './types'

const makeApiRating = (
  overrides: Partial<AcmgRating$Api> = {},
): AcmgRating$Api => ({
  sodar_uuid: 'rating-uuid-1',
  release: 'GRCh38',
  chromosome: '17',
  start: 1000,
  end: 5000,
  sv_type: 'DEL',
  sv_sub_type: 'DEL',
  class_override: 5,
  ...overrides,
})

describe('AcmgRating', () => {
  test.each(['DEL', 'DUP', 'INV', 'CNV'])(
    'roundtrips sv_type %s through fromJson and toJson',
    (svType) => {
      const payload = makeApiRating({
        sv_type: svType,
        sv_sub_type: svType,
      })

      const parsed = AcmgRating.fromJson(payload)

      expect(parsed.svType).toBe(svType)
      expect(parsed.classOverride).toBe(5)
      expect(parsed.sodarUuid).toBe('rating-uuid-1')
      expect(AcmgRating.toJson(parsed)).toEqual(payload)
    },
  )

  test('matches a CNV result row in strucvarEqual', () => {
    const strucvar = strucvarFromResultRow({
      release: 'GRCh38',
      chromosome: 'chr17',
      chromosome2: 'chr17',
      start: 1000,
      end: 5000,
      sv_type: 'CNV',
    })
    const parsed = AcmgRating.fromJson(
      makeApiRating({ sv_type: 'CNV', sv_sub_type: 'CNV' }),
    )

    expect(strucvarEqual(parsed, strucvar as any)).toBe(true)
  })
})
