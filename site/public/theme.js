// Run in the head so the saved scheme applies before the first paint.
{
  const key = 'moon-lander-blood.theme'
  const root = document.documentElement

  function restore() {
    try {
      const saved = localStorage.getItem(key)
      root.dataset.theme = saved === 'light' || saved === 'dark' ? saved : 'system'
    } catch {
      // Storage can be disabled. Keep any choice made on this page.
      root.dataset.theme ??= 'system'
    }
  }

  restore()
  document.addEventListener('DOMContentLoaded', () => {
    const picker = document.getElementById('theme')
    function selectTheme() {
      picker.querySelector(`input[value="${root.dataset.theme}"]`).checked = true
    }

    selectTheme()
    picker.hidden = false
    picker.addEventListener('change', event => {
      root.dataset.theme = event.target.value
      try {
        localStorage.setItem(key, root.dataset.theme)
      } catch {
        // The current page still follows the selection.
      }
    })

    function sync() {
      restore()
      selectTheme()
    }

    window.addEventListener('storage', event => {
      if (event.key === key || event.key === null) sync()
    })
    window.addEventListener('pageshow', event => {
      if (event.persisted) sync()
    })
  })
}
