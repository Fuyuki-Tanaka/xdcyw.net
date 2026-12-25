const field = document.querySelector('#lookup')
const count = document.querySelector('#count')
const clean = s => s.normalize('NFKC').toLowerCase().trim()
const entries = [...document.querySelectorAll('#results a')].map(link => ({
  link, text: clean(link.textContent + ' ' + link.href)
}))
function filter() {
  const words = clean(field.value).split(/\s+/).filter(Boolean)
  let matches = 0
  for (const {link, text} of entries) {
    link.hidden = !words.every(word => text.includes(word))
    if (!link.hidden) matches++
  }
  count.textContent = matches ? matches + '件' : '見つかりませんでした。言葉を短くしてみてください。'
}
field.addEventListener('input', filter)
window.addEventListener('pageshow', filter)
field.parentElement.hidden = false
filter()
