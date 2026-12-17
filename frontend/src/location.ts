// A recent device fix is sufficient for the weather grid. Only activate
// high-accuracy positioning if the browser cannot supply a quick fix.
export function locateForWeather(gps: Geolocation): Promise<GeolocationPosition> {
  return new Promise((resolve, reject) => {
    // Browser timeouts can exclude time spent waiting for a permission prompt.
    let finished = false
    const deadline = setTimeout(() => fail({ code: 3 }), 18000)
    function fail(error: unknown) {
      finished = true
      clearTimeout(deadline)
      reject(error)
    }
    function attempt(precise: boolean) {
      try {
        gps.getCurrentPosition(position => {
          if (finished) return
          finished = true
          clearTimeout(deadline)
          resolve(position)
        }, error => {
          if (finished) return
          if (!precise && (error.code === 2 || error.code === 3)) attempt(true)
          else fail(error)
        }, {
          enableHighAccuracy: precise,
          maximumAge: precise ? 0 : 300000,
          timeout: precise ? 10000 : 5000,
        })
      } catch (error) {
        fail(error)
      }
    }
    attempt(false)
  })
}
