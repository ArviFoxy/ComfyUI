import { app } from "../../scripts/app.js"
import { api } from "../../scripts/api.js"

function configureGemini() {
  const dialog = document.createElement("dialog")
  dialog.style.cssText = "max-width:26rem;padding:1.5rem;border-radius:12px;background:var(--comfy-menu-bg);color:var(--input-text)"
  dialog.innerHTML = `<form>
    <strong>Gemini API key</strong>
    <p>Used by Gemini nodes on this local server until restart. Google may charge for requests. Other local clients share this session.</p>
    <input type="password" aria-label="Gemini API key" autocomplete="off" spellcheck="false"
      placeholder="Google AI Studio key" style="width:100%;padding:0.5rem" required>
    <p role="alert"></p>
    <div style="display:flex;gap:0.6rem;justify-content:flex-end">
      <button type="button">Cancel</button><button type="button">Disable</button>
      <button type="submit">Apply</button>
    </div></form>`
  const [cancel, disable] = dialog.querySelectorAll("button")
  const field = dialog.querySelector("input")
  async function save(key) {
    try {
      const response = await api.fetchApi("/gemini/session-key", {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ key })
      })
      if (!response.ok) throw new Error()
      dialog.close()
    } catch {
      dialog.querySelector("[role=alert]").textContent = "Could not update the key. Use a loopback address and check the key format."
    }
  }
  dialog.onclose = () => { field.value = ""; dialog.remove() }
  cancel.onclick = () => dialog.close()
  disable.onclick = () => save("")
  dialog.querySelector("form").onsubmit = event => { event.preventDefault(); save(field.value.trim()) }
  document.body.append(dialog)
  dialog.showModal()
}

app.registerExtension({
  name: "Gemini.Configuration",
  commands: [{ id: "Gemini.Configure", label: "Configure Gemini API key", function: configureGemini }],
  menuCommands: [{ path: ["Gemini"], commands: ["Gemini.Configure"] }]
})
