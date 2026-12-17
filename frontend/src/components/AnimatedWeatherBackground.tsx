import React from 'react'
import type { WeatherConditionCategory } from '../types/krishimitra'

interface AnimatedWeatherBackgroundProps {
  category: WeatherConditionCategory | 'idle'
  isDaytime?: boolean
}

const RAIN_DROPS = [
  { left: '6%', delay: '0s', duration: '1.15s', height: '18px' },
  { left: '13%', delay: '0.45s', duration: '1.3s', height: '22px' },
  { left: '20%', delay: '0.2s', duration: '1.1s', height: '16px' },
  { left: '28%', delay: '0.7s', duration: '1.25s', height: '24px' },
  { left: '35%', delay: '0.15s', duration: '1.2s', height: '20px' },
  { left: '43%', delay: '0.6s', duration: '1.05s', height: '18px' },
  { left: '51%', delay: '0.35s', duration: '1.3s', height: '22px' },
  { left: '59%', delay: '0.85s', duration: '1.15s', height: '17px' },
  { left: '66%', delay: '0.1s', duration: '1.2s', height: '21px' },
  { left: '74%', delay: '0.55s', duration: '1.1s', height: '19px' },
  { left: '82%', delay: '0.3s', duration: '1.28s', height: '23px' },
  { left: '90%', delay: '0.75s', duration: '1.18s', height: '18px' },
  { left: '95%', delay: '0.4s', duration: '1.22s', height: '20px' },
]

const WIND_STREAMS = [
  { top: '18%', delay: '0s', duration: '4.2s', width: '140px' },
  { top: '34%', delay: '1.1s', duration: '3.6s', width: '180px' },
  { top: '52%', delay: '0.5s', duration: '4.8s', width: '120px' },
  { top: '68%', delay: '1.8s', duration: '3.9s', width: '165px' },
  { top: '82%', delay: '2.4s', duration: '4.4s', width: '135px' },
]

const NIGHT_STARS = [
  { top: '14%', left: '14%', delay: '0s' },
  { top: '24%', left: '32%', delay: '1.2s' },
  { top: '12%', left: '52%', delay: '0.6s' },
  { top: '28%', left: '68%', delay: '1.8s' },
  { top: '18%', left: '85%', delay: '0.9s' },
]

function getGradientClass(category: WeatherConditionCategory | 'idle', isDaytime: boolean): string {
  if (category === 'sunny') {
    return isDaytime
      ? 'from-[#185D96] via-[#2678B8] to-[#4CA2D9]'
      : 'from-[#0E1A36] via-[#192B54] to-[#243B6E]'
  }
  if (category === 'windy') {
    return isDaytime
      ? 'from-[#19566E] via-[#27718C] to-[#3E90AA]'
      : 'from-[#10293B] via-[#1B3F56] to-[#285570]'
  }
  if (category === 'rainy') {
    return 'from-[#1C334D] via-[#294866] to-[#3A5D7D]'
  }
  if (category === 'thunderstorm') {
    return 'from-[#131C2E] via-[#1D2B45] to-[#2A3B59]'
  }
  if (category === 'foggy') {
    return 'from-[#425566] via-[#576D80] to-[#728799]'
  }
  if (category === 'cloudy') {
    return isDaytime
      ? 'from-[#34506E] via-[#466685] to-[#5F809E]'
      : 'from-[#1B2A3E] via-[#263B54] to-[#354E6B]'
  }
  return 'from-[#1E5640] via-[#256C50] to-[#328262]'
}

export const AnimatedWeatherBackground: React.FC<AnimatedWeatherBackgroundProps> = ({
  category,
  isDaytime = true,
}) => {
  const sky = React.useRef<HTMLDivElement>(null)
  React.useEffect(() => {
    const element = sky.current
    if (!element || typeof IntersectionObserver === 'undefined') return
    const observer = new IntersectionObserver(([entry]) => {
      element.classList.toggle('sky-paused', !entry.isIntersecting)
    })
    observer.observe(element)
    return () => observer.disconnect()
  }, [])
  const gradient = getGradientClass(category, isDaytime)

  return (
    <div
      ref={sky}
      aria-hidden="true"
      className={`absolute inset-0 overflow-hidden bg-gradient-to-br ${gradient} transition-all duration-700 pointer-events-none select-none`}
    >
      {/* Sunny / Clear Sky */}
      {category === 'sunny' && isDaytime && (
        <>
          <div className="absolute -top-16 -right-12 w-60 h-60 rounded-full bg-amber-200/25 blur-2xl km-anim-sun-pulse" />
          <div className="absolute -top-10 -right-8 w-44 h-44 rounded-full border-2 border-dashed border-amber-100/25 km-anim-sun-rays" />
          <div className="absolute top-5 right-7 w-16 h-16 rounded-full bg-gradient-to-br from-amber-200/80 to-yellow-300/40 shadow-[0_0_40px_rgba(253,224,71,0.45)] km-anim-sun-pulse" />
        </>
      )}

      {/* Clear Night */}
      {category === 'sunny' && !isDaytime && (
        <>
          <div className="absolute top-6 right-8 w-14 h-14 rounded-full bg-slate-100/80 shadow-[0_0_28px_rgba(226,232,240,0.45)]" />
          {NIGHT_STARS.map((star, idx) => (
            <span
              key={idx}
              style={{ top: star.top, left: star.left, animationDelay: star.delay }}
              className="absolute w-1.5 h-1.5 rounded-full bg-white/90 km-anim-star"
            />
          ))}
        </>
      )}

      {/* Drifting Clouds (Cloudy, Rainy, Thunderstorm, Windy) */}
      {(category === 'cloudy' ||
        category === 'rainy' ||
        category === 'thunderstorm' ||
        category === 'windy') && (
        <>
          <div className="absolute top-4 -left-20 w-44 h-14 rounded-full bg-white/15 blur-md km-anim-cloud-slow" />
          <div
            style={{ animationDelay: '-12s' }}
            className="absolute top-14 -left-24 w-56 h-16 rounded-full bg-white/12 blur-lg km-anim-cloud-med"
          />
          <div
            style={{ animationDelay: '-22s' }}
            className="absolute top-28 -left-16 w-40 h-12 rounded-full bg-white/10 blur-md km-anim-cloud-slow"
          />
        </>
      )}

      {/* Flowing Wind Streams */}
      {(category === 'windy' || category === 'cloudy') && (
        <div className="absolute inset-0">
          {WIND_STREAMS.slice(0, category === 'windy' ? 5 : 2).map((stream, idx) => (
            <div
              key={idx}
              style={{
                top: stream.top,
                width: stream.width,
                animationDelay: stream.delay,
                animationDuration: stream.duration,
              }}
              className="absolute -left-40 h-[2px] rounded-full bg-gradient-to-r from-transparent via-white/45 to-transparent km-anim-wind"
            />
          ))}
        </div>
      )}

      {/* Falling Raindrops (Rainy & Thunderstorm) */}
      {(category === 'rainy' || category === 'thunderstorm') && (
        <div className="absolute inset-0">
          {RAIN_DROPS.map((drop, idx) => (
            <span
              key={idx}
              style={{
                left: drop.left,
                height: drop.height,
                animationDelay: drop.delay,
                animationDuration: drop.duration,
              }}
              className="absolute -top-6 w-[2px] rounded-full bg-gradient-to-b from-transparent via-sky-100/75 to-sky-200/90 km-anim-rain"
            />
          ))}
        </div>
      )}

      {/* Subtle Lightning Flash (Thunderstorm) */}
      {category === 'thunderstorm' && (
        <div className="absolute inset-0 bg-sky-100/80 km-anim-lightning" />
      )}

      {/* Soft Moving Mist (Foggy) */}
      {category === 'foggy' && (
        <>
          <div className="absolute inset-x-[-15%] top-6 h-20 rounded-full bg-white/20 blur-2xl km-anim-fog" />
          <div
            style={{ animationDelay: '-7s' }}
            className="absolute inset-x-[-15%] bottom-8 h-24 rounded-full bg-white/18 blur-2xl km-anim-fog"
          />
        </>
      )}

      {/* Subtle Contrast Scrim for Crisp Text Readability */}
      <div className="absolute inset-0 bg-gradient-to-b from-black/15 via-black/10 to-black/35" />
    </div>
  )
}
