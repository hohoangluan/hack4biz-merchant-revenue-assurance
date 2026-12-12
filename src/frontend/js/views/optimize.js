(function (Finora) {
'use strict';

const { goalNames, planStatus, sourceIndexes } = Finora.state.scenario;
const { btn, head, ic, iconBox, linkBtn, pill } = Finora.components.ui;
const { shop, state } = Finora.state.store;
const { columnsCard, feeCard, gaugeCard, heroArt, timingCard } = Finora.components.scenarioCharts;
const { chatPanel, paintSim, renderLog } = Finora.components.scenarioChat;

function planCard(s, plan) {
  const at = !plan ? 0 : { saved: 2, tracking: 3, evaluated: 4 }[plan.status];
  const steps = ['Mô phỏng', 'Lưu kế hoạch', 'Bạn triển khai', 'Đối chiếu'].map((label, k) => `<li class="${k < at ? 'done' : k === at ? 'now' : ''}">${label}</li>`).join('');
  return `<section class="card rv-card os-card" aria-labelledby="plan-title"><div class="panel-head"><div><h2 id="plan-title">Kế hoạch và theo dõi</h2><small>${plan ? `${goalNames[plan.goal]} · Chuyển ${plan.share}% · ${planStatus(plan)}` : 'Chưa có kế hoạch cho cửa hàng này.'}</small></div>${plan ? linkBtn('Xem kế hoạch', 'panel:plan') : ''}</div>
    <ol class="rv-steps" aria-label="Các bước của kế hoạch">${steps}</ol>
    <div class="drawer-box vp"><div class="inline">${iconBox('bank', 'info')}<div><h3>${s.provider}</h3><p class="muted small">Phương án so sánh · Cần báo giá và SLA</p></div></div>${linkBtn('Điều kiện áp dụng', 'panel:vpbank')}</div></section>`;
}

/* ---- Màn chính ---- */
function optimization() {
  const s = shop(), sc = state.scenario, plan = state.goals[state.store];
  if (!sourceIndexes().includes(sc.from)) sc.from = sourceIndexes()[0];
  return `${head('Tối ưu kênh thu tiền', 'Kịch bản đang mô phỏng. Muốn thử cách khác, nhắn cho trợ lý.', btn('Quản lý đồng ý', 'panel:consent', 'shield'))}<div class="opt-split"><div class="opt-main" id="opt-sim">
    <section class="card opt-hero" aria-labelledby="hero-title"><div class="hero-copy">
        <div class="hero-top">${pill('Mô phỏng', 'info')}<span class="hero-goal" data-bind="goalLabel"></span></div>
        <h2 id="hero-title" data-bind="headline"></h2>
        <div class="hero-big"><small>Phí có thể giảm</small><strong class="num" data-bind="saving"></strong><span data-bind="savingNote"></span></div>
        <div class="hero-stats"><div><small>Giá trị chuyển</small><b class="num" data-bind="moved"></b></div><div><small>Tiền về</small><b data-bind="timeText"></b></div><div><small>Phí kênh chuyển đi</small><b class="num" data-bind="srcFee"></b></div></div>
      </div><div class="hero-art">${heroArt()}</div>
      <dl class="hero-params" aria-label="Giả định đang mô phỏng"><div><dt>Mục tiêu</dt><dd data-bind="paramGoal"></dd></div><div><dt>Chuyển từ</dt><dd data-bind="paramFrom"></dd></div><div class="par-share"><dt>Tỷ trọng chuyển sang QR cổng</dt><dd><b data-bind="paramShare"></b><span class="meter" aria-hidden="true"><i data-meter></i></span></dd></div></dl>
      <p class="hero-hint">${ic('spark')}Muốn đổi giả định? Nhắn cho trợ lý ở khung bên phải.</p>
      <div class="hero-actions">${btn('Lưu kế hoạch', 'save-plan', 'check', 'primary')}${btn('Xem giả định', 'panel:assumptions', 'info')}</div></section>
    ${feeCard(s)}
    <div class="os-row a">${columnsCard()}${gaugeCard()}</div>
    <div class="os-row b">${timingCard()}${planCard(s, plan)}</div>
  </div>${chatPanel()}</div>`;
}


function initOptimize() {
  paintSim();
  renderLog();
}

Finora.views.optimize = { optimization, initOptimize };
})(window.Finora);
