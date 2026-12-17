import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import type { FieldDay } from '../types/krishimitra'

const icons = {
  sunny: 'clear_day', cloudy: 'cloud', rainy: 'rainy', thunderstorm: 'thunderstorm',
  foggy: 'foggy', windy: 'air', unknown: 'help',
}

function calendarFile(date: string, title: string) {
  const day = date.replaceAll('-', '')
  const stamp = new Date().toISOString().replace(/[-:]/g, '').split('.')[0] + 'Z'
  const lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//KrishiMitra//Field Planner//EN',
    'BEGIN:VEVENT', 'UID:field-' + day + '@krishimitra.local', 'DTSTAMP:' + stamp,
    'DTSTART;VALUE=DATE:' + day, 'SUMMARY:' + title, 'END:VEVENT', 'END:VCALENDAR', '']
  const link = document.createElement('a')
  link.href = 'data:text/calendar;charset=utf-8,' + encodeURIComponent(lines.join('\r\n'))
  link.download = 'field-check-' + date + '.ics'
  link.click()
}

export function FieldWeek({days, lang}: {days: FieldDay[], lang: string}) {
  const {t} = useTranslation()
  const [selected, select] = useState(0)
  const day = days[selected] ?? days[0]
  const format = (date: string, full = false) => new Date(date + 'T12:00:00').toLocaleDateString(lang,
    full ? {weekday: 'long', day: 'numeric', month: 'short'} : {weekday: 'short'})
  const value = (n: number | null, unit: string) => n == null ? '—' : n + unit
  return <section className="field-week" aria-label={t('planner.title')}>
    <div className="flex items-center justify-between flex-wrap gap-2">
      <h3 className="font-semibold">{t('planner.title')}</h3>
      <a href="https://open-meteo.com/" target="_blank" rel="noreferrer" className="text-xs underline underline-offset-4">
        {t('planner.forecast')} · Open-Meteo
      </a>
    </div>
    <div className="week-strip">
      {days.map((d, i) => <button key={d.date} type="button" aria-pressed={d === day}
        aria-label={format(d.date,true) + ', ' + d.condition} onClick={() => select(i)}>
        <span>{format(d.date)}</span>
        <span className="material-symbols-outlined" aria-hidden="true">{icons[d.category]}</span>
        <b>{value(d.high === null ? null : Math.round(d.high), '°')}</b>
        <small>{value(d.chance, '%')}</small>
      </button>)}
    </div>
    <div className="week-selection">
      <div key={day.date} aria-live="polite">
        <strong>{format(day.date,true)} · {day.condition}</strong>
        <p>{t('planner.range')} {value(day.high,'°')} / {value(day.low,'°')} · {t('planner.chance')} {value(day.chance,'%')} · {value(day.rain,' mm')}</p>
      </div>
      <button type="button" onClick={() => calendarFile(day.date, t('planner.check'))}>
        <span aria-hidden="true" className="material-symbols-outlined">calendar_add_on</span>
        {t('planner.calendar')}
      </button>
    </div>
  </section>
}
