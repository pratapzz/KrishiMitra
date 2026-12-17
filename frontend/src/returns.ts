export function amount(raw: string) {
  const text = raw.trim().replace(/[০-৯०-९]/g, c => String(c.charCodeAt(0) - (c >= '০' ? 2534 : 2406)))
  return /^(?:\d+\.?\d*|\.\d+)$/.test(text) && Number.isFinite(+text) ? Number(text) : NaN
}

export function estimate(hectares:number, rate:number, unsold:number, price:number, cost:number) {
  if (![hectares, rate, unsold].every(Number.isFinite) || hectares <= 0 || rate <= 0 || unsold < 0 || unsold > 100) return null
  const harvest = hectares * rate
  const sale = harvest * (100 - unsold) / 100
  const income = price * sale
  return { harvest, sale, income, net: income - cost, breakEven: sale > 0 ? cost / sale : NaN }
}
