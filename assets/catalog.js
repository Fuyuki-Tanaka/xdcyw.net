const filters = document.querySelector('.tabs')
filters.hidden = false
filters.addEventListener('click', event => {
  const selected = event.target.closest('button')
  if (!selected) return
  filters.querySelectorAll('button').forEach(btn => btn.setAttribute('aria-pressed', String(btn === selected)))
  document.querySelectorAll('[data-group]').forEach(item => {
    item.hidden = selected !== filters.firstElementChild && item.dataset.group !== selected.textContent
  })
})
