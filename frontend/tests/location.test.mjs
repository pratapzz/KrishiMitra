import assert from 'node:assert/strict'
import test from 'node:test'
import { locateForWeather } from '../src/location.ts'

test('uses a recent device fix without starting a watch', async () => {
  const position = { coords: { latitude: 22.5726, longitude: 88.3639 } }
  const result = await locateForWeather({
    getCurrentPosition(success, _error, options) {
      assert.equal(options.enableHighAccuracy, false)
      assert.equal(options.maximumAge, 300000)
      success(position)
    },
  })
  assert.equal(result, position)
})

for (const code of [2, 3]) {
  test('retries once with fresh GPS after location error ' + code, async () => {
    const modes = []
    await assert.rejects(locateForWeather({
      getCurrentPosition(_success, fail, options) {
        modes.push(options.enableHighAccuracy)
        fail({ code })
      },
    }), { code })
    assert.deepEqual(modes, [false, true])
  })
}

test('permission denial returns immediately without retrying', async () => {
  let attempts = 0
  await assert.rejects(locateForWeather({
    getCurrentPosition(_success, fail) {
      attempts++
      fail({ code: 1 })
    },
  }), { code: 1 })
  assert.equal(attempts, 1)
})
