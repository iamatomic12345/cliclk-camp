(() => {
  const root = document.querySelector("#egat");
  const get = selector => root.querySelector(selector);
  const form = get("form");
  const input = get("textarea"), status = get("#eg-status"), log = get("#eg-log");
  let ready = false;
  function busy(active, message = "") {
    status.textContent = message;
    status.classList.toggle("busy", active);
    for (const button of [get("#eg-new"), form.querySelector("button"), input]) button.disabled = active || !ready;
  }
  async function api(options) {
    const response = await fetch("/api/chat", options);
    if (!response.ok) throw Error("ทำรายการไม่สำเร็จ กรุณาลองอีกครั้ง");
    return response.json();
  }
  function show(turn) {
    const user = document.createElement("article"), reply = document.createElement("article");
    user.className = "user";
    user.textContent = turn.question;
    reply.innerHTML = turn.html;
    if (turn.sources.length) {
      const refs = document.createElement("small");
      refs.textContent = "อ้างอิง · " + turn.sources.join(" / ");
      reply.append(refs);
    }
    log.append(user, reply);
    log.scrollTop = log.scrollHeight;
  }
  async function loadHistory() {
    busy(true, "กำลังโหลดประวัติ");
    try {
      (await api()).forEach(show);
      ready = true;
      busy(false);
      input.focus();
    } catch { busy(false, "โหลดประวัติไม่ได้ กรุณารีเฟรชหน้าเว็บ"); }
  }
  loadHistory();
  form.onsubmit = async event => {
    event.preventDefault();
    const question = input.value.trim();
    if (!question || input.disabled) return;
    busy(true, "กำลังค้นข้อมูลและเตรียมคำตอบ");
    try {
      show(await api({method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({question})}));
      input.value = "";
      busy(false);
    } catch { busy(false, "ส่งคำถามไม่สำเร็จ ข้อความยังอยู่ กดส่งเพื่อลองอีกครั้ง"); }
    input.focus();
  };
  get("#eg-new").onclick = async () => {
    if (!confirm("ล้างประวัติแชทนี้และเริ่มใหม่หรือไม่?")) return;
    busy(true, "กำลังเริ่มแชทใหม่");
    try { await api({method:"DELETE"}); log.replaceChildren(); busy(false); input.focus(); }
    catch { busy(false, "ล้างประวัติไม่สำเร็จ กรุณาลองอีกครั้ง"); }
  };
})();
