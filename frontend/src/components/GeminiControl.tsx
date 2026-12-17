import {useState} from 'react'
import {useTranslation} from 'react-i18next'
import {connect,connected,modelName} from '../api/gemini'

export function GeminiControl({disabled}:{disabled:boolean}) {
  const {t}=useTranslation()
  const [active,setActive]=useState(connected)
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState(false)
  return <details className="rounded-2xl bg-surface-card p-4 text-sm">
    <summary className="cursor-pointer font-semibold">{active?'✓ ':''}{modelName} · {t(active?'gem.remove':'gem.connect')}</summary>
    <p className="my-2">{t('gem.hint')}</p>
    <form className="flex flex-wrap gap-2 items-center" onSubmit={async e=>{
      e.preventDefault()
      const form=e.currentTarget
      setBusy(true)
      setError(false)
      try {
        await connect(active?'':String(new FormData(form).get('token')).trim())
        form.reset()
        setActive(connected())
        if(connected()) form.closest('details')?.removeAttribute('open')
      } catch {setError(true)} finally {setBusy(false)}
    }}>
      {!active && <><a href="https://aistudio.google.com/apikey" target="_blank" rel="noreferrer" className="underline">Google AI Studio</a>
        <input required name="token" type="password" autoComplete="off" aria-label="Gemini API key" placeholder="Gemini API key" className="border rounded-xl p-2 min-w-0 flex-1"/></>}
      <button disabled={disabled||busy} className="bg-primary text-on-primary rounded-xl p-2">{busy?'…':t(active?'gem.remove':'gem.connect')}</button>
    </form>
    {error && <p role="alert">{t('gem.fail')}</p>}
  </details>
}
