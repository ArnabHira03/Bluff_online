import { describe, expect, it } from 'vitest'
import { errorDetail } from './api'

describe('errorDetail', () => {
  it('uses the server detail string', () => {
    expect(errorDetail(409, { detail: 'nickname taken' })).toBe('nickname taken')
    expect(errorDetail(404, { detail: 'room not found' })).toBe('room not found')
  })

  it('uses the first validation message for list details', () => {
    expect(errorDetail(422, { detail: [{ msg: 'Field required', loc: ['body', 'nickname'] }] })).toBe('Field required')
  })

  it('falls back to the status', () => {
    expect(errorDetail(500, null)).toBe('request failed (500)')
    expect(errorDetail(502, { detail: '' })).toBe('request failed (502)')
    expect(errorDetail(422, { detail: [] })).toBe('request failed (422)')
  })
})
