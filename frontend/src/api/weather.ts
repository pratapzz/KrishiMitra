import type { LiveWeatherData, WeatherConditionCategory } from '../types/krishimitra'

function condition(code:number, lang:string): [WeatherConditionCategory,string] {
  const index = lang === 'bn' ? 1 : lang === 'hi' ? 2 : 0
  if (code >= 95) return ['thunderstorm',['Thunderstorm','বজ্রপাত','गरज'][index]]
  if (code >= 71 && code <= 77 || code === 85 || code === 86) return ['cloudy',['Snow','তুষারপাত','बर्फ़बारी'][index]]
  if (code >= 51) return ['rainy',['Rain','বৃষ্টি','बारिश'][index]]
  if (code >= 45) return ['foggy',['Fog','কুয়াশা','कोहरा'][index]]
  if (code >= 2) return ['cloudy',['Cloudy','মেঘলা','बादल'][index]]
  return ['sunny',['Clear','পরিষ্কার','साफ़'][index]]
}

// Shared hosting can exhaust the provider's per-IP allowance. Send only
// rounded coordinates and forecast fields, never app headers or credentials.
export async function browserWeather(lat:number, lon:number, lang:string):Promise<LiveWeatherData> {
  const query = new URLSearchParams({
    latitude:lat.toFixed(2), longitude:lon.toFixed(2), timezone:'auto', forecast_days:'7',
    current:'temperature_2m,relative_humidity_2m,apparent_temperature,is_day,precipitation,weather_code,cloud_cover,pressure_msl,wind_speed_10m,wind_direction_10m,wind_gusts_10m,dew_point_2m',
    hourly:'precipitation_probability,uv_index,visibility',
    daily:'sunrise,sunset,precipitation_sum,precipitation_probability_max,temperature_2m_max,temperature_2m_min,weather_code'
  })
  const res = await fetch('https://api.open-meteo.com/v1/forecast?'+query,{
    signal:AbortSignal.timeout(12000),credentials:'omit',referrerPolicy:'no-referrer'
  })
  if (!res.ok) throw Error('Weather unavailable')
  const {current:c, daily:d, hourly:h, timezone} = await res.json()
  const i = h.time.indexOf(c.time.slice(0,13)+':00')
  if (i<0 || ![c.temperature_2m,c.relative_humidity_2m,c.precipitation,c.weather_code,
    h.precipitation_probability[i],h.uv_index[i]].every(Number.isFinite)) throw Error('Incomplete forecast')
  const [condition_category,condition_text] = condition(c.weather_code,lang)
  return {
    provider:'open_meteo',provider_label:'Open-Meteo',is_fallback:true,google_weather_configured:false,
    location_name:lat.toFixed(2)+', '+lon.toFixed(2),latitude:lat,longitude:lon,
    temperature:c.temperature_2m,humidity:c.relative_humidity_2m,feels_like:c.apparent_temperature,
    pressure_hpa:c.pressure_msl,rainfall:c.precipitation,rain_probability:h.precipitation_probability[i],
    cloud_cover:c.cloud_cover,uv_index:h.uv_index[i],dew_point:c.dew_point_2m,
    visibility_km:h.visibility[i]==null?null:h.visibility[i]/1000,
    wind_speed_kmh:c.wind_speed_10m,wind_gust_kmh:c.wind_gusts_10m,wind_direction_deg:c.wind_direction_10m,
    wind_direction_cardinal:['N','NE','E','SE','S','SW','W','NW'][Math.round(c.wind_direction_10m/45)%8],
    sunrise:d.sunrise[0],sunset:d.sunset[0],is_daytime:!!c.is_day,
    condition_category,condition_text,icon_url:null,observed_at:c.time,timezone,note:'',
    forecast:d.time.map((date:string,j:number)=>{
      const [category,description]=condition(d.weather_code[j],lang)
      return {date,high:d.temperature_2m_max[j],low:d.temperature_2m_min[j],rain:d.precipitation_sum[j],
        chance:d.precipitation_probability_max[j],category,condition:description}
    })
  }
}
