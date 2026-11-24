/* v16 extension for the pinned local webMUSHRA build. No system names or
 * identity mapping are embedded here. Enable with sc203Supplementary: true. */
(function () {
  "use strict";
  const questions = {
    vi: [
      ["voice_artifacts", "Giọng hát có bị gãy, vỡ hoặc xuất hiện âm lạ không?",
        "0 = không nhận thấy; 100 = rất rõ", "Không có giọng hát"],
      ["transient_sharpness", "Tiếng gõ/trống có rõ nét so với Reference không?",
        "0 = rất nhòe; 100 = rõ nét như Reference", "Không có tiếng gõ/trống"]
    ],
    en: [
      ["voice_artifacts", "Is there voice breakage, distortion or an unusual vocal artifact?",
        "0 = not noticeable; 100 = very noticeable", "No vocals present"],
      ["transient_sharpness", "How sharp are percussion/drum transients relative to Reference?",
        "0 = very blurred; 100 = as sharp as Reference", "No percussion/drums present"]
    ]
  };
  const originalRender = MushraPage.prototype.render;
  const originalStore = MushraPage.prototype.store;
  const originalNext = PageManager.prototype.nextPage;

  function element(tag, text, parent) {
    const e = document.createElement(tag);
    if (text !== undefined) e.textContent = text;
    if (parent) parent.appendChild(e);
    return e;
  }

  MushraPage.prototype.render = function (parent) {
    originalRender.call(this, parent);
    if (!this.pageConfig.sc203Supplementary) return;
    const page = this;
    const language = this.pageConfig.sc203Language === "vi" ? "vi" : "en";
    const vi = language === "vi";
    this.sc203Answers = this.sc203Answers || {};
    const container = element("section", undefined, parent[0] || parent);
    container.className = "sc203-supplementary";
    element("style", ".sc203-supplementary{text-align:left;margin:1.5rem auto;max-width:1050px}"+
      ".sc203-supplementary .sc203-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:1rem}"+
      ".sc203-supplementary fieldset{border:1px solid #c5c9cf;border-radius:6px;padding:1rem;background:#fafbfc;min-width:0}"+
      ".sc203-supplementary legend{font-weight:bold;padding:0 .4rem}"+
      ".sc203-supplementary label{display:block;line-height:1.5;margin-bottom:.4rem}"+
      ".sc203-supplementary select,.sc203-supplementary input,.sc203-supplementary button{font:inherit;min-height:2.5rem;padding:.35rem;border:1px solid #8c929b;border-radius:4px}"+
      ".sc203-supplementary input{width:5.5rem;box-sizing:border-box;margin-left:.4rem}"+
      ".sc203-supplementary input:disabled{background:#eceff2;color:#777}"+
      ".sc203-supplementary select{max-width:calc(100% - 6.5rem)}", container);
    element("h3", vi ? "Hai câu bổ sung" : "Two additional questions", container);
    element("p", vi
      ? "Số điều kiện dưới đây khớp với phần nghe ở trên. Chấm từng điều kiện hoặc chọn không áp dụng/không đánh giá được."
      : "Condition numbers match the listening controls above. Rate each condition or explicitly choose not applicable/cannot judge.", container);
    this.sc203Error = element("p", "", container);
    this.sc203Error.setAttribute("role", "alert");
    this.sc203Error.style.color = "#a00020";
    const cards = element("div", undefined, container);
    cards.className = "sc203-cards";
    const conditions = this.mushraAudioControl.getConditions();
    conditions.forEach(function (condition, index) {
      const id = condition.getId();
      const answers = page.sc203Answers[id] = page.sc203Answers[id] || {};
      const card = element("fieldset", undefined, cards);
      element("legend", (vi ? "Điều kiện " : "Condition ") + (index + 1), card);
      const play = element("button", vi ? "Nghe lại" : "Listen again", card);
      play.type = "button";
      play.setAttribute("data-role", "none");
      play.addEventListener("click", function () { page.btnCallbackCondition(index); });
      questions[language].forEach(function (question) {
        const [name, label, scale, absent] = question;
        const answer = answers[name] = answers[name] || {status: "", score: null};
        const row = element("div", undefined, card);
        row.style.marginTop = "0.8rem";
        const labelEl = element("label", label + " " + scale, row);
        const status = element("select", undefined, row);
        status.setAttribute("data-role", "none");
        status.id = page.pageConfig.id + "_" + id + "_" + name + "_status";
        status.setAttribute("aria-label", label + (vi ? " — trạng thái" : " — status"));
        [["", vi ? "Chọn câu trả lời" : "Choose an answer"],
          ["rated", vi ? "Chấm điểm" : "Provide a rating"],
          ["not_present", absent],
          ["cannot_judge", vi ? "Không đánh giá được" : "Cannot judge"]].forEach(function (option) {
          const opt = element("option", option[1], status); opt.value = option[0];
        });
        const score = element("input", undefined, row);
        score.setAttribute("data-role", "none");
        score.type = "number"; score.min = "0"; score.max = "100"; score.step = "1";
        score.placeholder = "0–100";
        score.id = page.pageConfig.id + "_" + id + "_" + name + "_score";
        labelEl.htmlFor = score.id;
        score.setAttribute("aria-label", label + " (0–100)");
        status.value = answer.status;
        score.value = answer.score === null ? "" : String(answer.score);
        score.disabled = answer.status !== "rated";
        status.addEventListener("change", function () {
          answer.status = status.value;
          score.disabled = status.value !== "rated";
          if (score.disabled) { answer.score = null; score.value = ""; }
        });
        score.addEventListener("input", function () {
          answer.score = score.value === "" ? null : Number(score.value);
        });
      });
    });
  };

  MushraPage.prototype.sc203Validate = function () {
    if (!this.pageConfig.sc203Supplementary) return true;
    const page = this;
    const ok = this.mushraAudioControl.getConditions().every(function (condition) {
      const answers = (page.sc203Answers || {})[condition.getId()] || {};
      return ["voice_artifacts", "transient_sharpness"].every(function (name) {
        const a = answers[name];
        if (!a) return false;
        if (a.status === "rated") return typeof a.score === "number" &&
          Number.isFinite(a.score) && a.score >= 0 && a.score <= 100;
        return ["not_present", "cannot_judge"].includes(a.status) && a.score === null;
      });
    });
    if (this.sc203Error) this.sc203Error.textContent = ok ? "" :
      (this.pageConfig.sc203Language === "vi"
        ? "Vui lòng trả lời cả hai câu cho mỗi điều kiện. Có thể chọn không áp dụng hoặc không đánh giá được."
        : "Please answer both questions for each condition. Not applicable and cannot judge are valid choices.");
    return ok;
  };

  PageManager.prototype.nextPage = function () {
    const page = this.getCurrentPage();
    if (page && page.sc203Validate && !page.sc203Validate()) return false;
    return originalNext.call(this);
  };

  MushraPage.prototype.store = function () {
    if (this.pageConfig.sc203Supplementary && !this.sc203Validate()) {
      throw new Error("Incomplete v16 supplementary answers");
    }
    originalStore.call(this);
    if (!this.pageConfig.sc203Supplementary) return;
    const trial = this.session.trials[this.session.trials.length - 1];
    const answers = this.sc203Answers;
    trial.responses.forEach(function (response) {
      if (!answers[response.stimulus]) throw new Error("Unknown blind condition");
      // Upstream range-input values are strings; emit typed numeric data.
      if (response.score === "" || !Number.isFinite(Number(response.score)) ||
          Number(response.score) < 0 || Number(response.score) > 100) {
        throw new Error("Invalid overall score");
      }
      response.score = Number(response.score);
      response.supplementary = JSON.parse(JSON.stringify(answers[response.stimulus]));
    });
  };
})();
