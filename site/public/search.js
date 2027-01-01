// The index and its links work without scripting. Filtering stays on the page.
const search = document.querySelector('.search')
const input = search.querySelector('input')
const status = search.querySelector('[role=status]')
const links = [...document.querySelectorAll('.result')]
const groups = document.querySelectorAll('.topic, .namespace')

function filter() {
  const terms = input.value.toLowerCase().trim().split(/\s+/)
  let count = 0
  for (const link of links) {
    const text = link.dataset.search.toLowerCase()
    link.hidden = !terms.every(term => text.includes(term))
    if (!link.hidden) count++
  }
  for (const group of groups) {
    group.hidden = !group.querySelector('.result:not([hidden])')
  }
  status.textContent = count === 0 ? 'No matches. Try another name or clear the search.'
    : count === links.length ? '' : count === 1 ? '1 match' : count + ' matches'
}

input.addEventListener('input', filter)
input.addEventListener('keydown', event => {
  if (event.key === 'Escape') {
    input.value = ''
    filter()
  }
  if (event.key === 'Enter' && !event.isComposing) {
    const query = input.value.trim().toLowerCase()
    const exact = links.find(link => link.hash.slice(1).toLowerCase() === query)
    const target = exact || document.querySelector('.result:not([hidden])')
    if (target) {
      event.preventDefault()
      target.click()
    }
  }
})
document.addEventListener('keydown', event => {
  if (event.key === '/' && !event.altKey && !event.metaKey && !event.ctrlKey && event.target !== input) {
    event.preventDefault()
    input.focus()
  }
})
window.addEventListener('pageshow', filter)
search.hidden = false
filter()
