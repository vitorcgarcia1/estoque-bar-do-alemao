(() => {
  "use strict";

  const API_BASE =
    window.location.protocol === "file:" ||
    (window.location.hostname === "127.0.0.1" && window.location.port !== "5000" && window.location.port !== "")
      ? "http://127.0.0.1:5000/api"
      : `${window.location.origin}/api`;

  const STORAGE_TOKEN = "bda_token";
  const STORAGE_USER = "bda_usuario";
  const STORAGE_CONTRAST = "bda_high_contrast";
  const STORAGE_FONT_SCALE = "bda_font_scale";

  /* =========================================================
     ACESSIBILIDADE (Alto Contraste + Fonte Dinâmica)
     ========================================================= */
  function applyAccessibilityState() {
    const isHighContrast = localStorage.getItem(STORAGE_CONTRAST) === "true";
    const fontScale = localStorage.getItem(STORAGE_FONT_SCALE) || "100";

    document.body.classList.toggle("high-contrast", isHighContrast);
    if (fontScale === "100") {
      document.documentElement.removeAttribute("data-font-scale");
    } else {
      document.documentElement.setAttribute("data-font-scale", fontScale);
    }

    const contrastBtn = document.getElementById("a11yContrastToggle");
    if (contrastBtn) {
      contrastBtn.setAttribute("aria-pressed", String(isHighContrast));
      contrastBtn.classList.toggle("is-active", isHighContrast);
    }

    const incBtn = document.getElementById("a11yFontInc");
    const resetBtn = document.getElementById("a11yFontReset");
    if (incBtn) incBtn.classList.toggle("is-active", fontScale !== "100");
    if (resetBtn) resetBtn.classList.toggle("is-active", fontScale === "100");

    const statusPill = document.getElementById("a11yStatusPill");
    if (statusPill) {
      const partes = [];
      if (isHighContrast) partes.push("Alto Contraste ATIVO");
      if (fontScale !== "100") partes.push(`Fonte ampliada (${fontScale}%)`);
      statusPill.textContent = partes.length
        ? `Acessibilidade ativa: ${partes.join(" • ")}`
        : "";
    }
  }

  function initAccessibilityControls() {
    applyAccessibilityState();

    const decBtn = document.getElementById("a11yFontDec");
    const resetBtn = document.getElementById("a11yFontReset");
    const incBtn = document.getElementById("a11yFontInc");
    const contrastBtn = document.getElementById("a11yContrastToggle");

    const scales = ["100", "115", "130"];

    if (incBtn) {
      incBtn.addEventListener("click", () => {
        const atual = localStorage.getItem(STORAGE_FONT_SCALE) || "100";
        const idx = Math.min(scales.indexOf(atual) + 1, scales.length - 1);
        localStorage.setItem(STORAGE_FONT_SCALE, scales[idx]);
        applyAccessibilityState();
      });
    }

    if (decBtn) {
      decBtn.addEventListener("click", () => {
        const atual = localStorage.getItem(STORAGE_FONT_SCALE) || "100";
        const idx = Math.max(scales.indexOf(atual) - 1, 0);
        localStorage.setItem(STORAGE_FONT_SCALE, scales[idx]);
        applyAccessibilityState();
      });
    }

    if (resetBtn) {
      resetBtn.addEventListener("click", () => {
        localStorage.setItem(STORAGE_FONT_SCALE, "100");
        applyAccessibilityState();
      });
    }

    if (contrastBtn) {
      contrastBtn.addEventListener("click", () => {
        const atual = localStorage.getItem(STORAGE_CONTRAST) === "true";
        localStorage.setItem(STORAGE_CONTRAST, String(!atual));
        applyAccessibilityState();
      });
    }
  }

  /* =========================================================
     UTILITÁRIOS
     ========================================================= */
  function getToken() {
    return localStorage.getItem(STORAGE_TOKEN) || "";
  }

  function getSavedUser() {
    try {
      const raw = localStorage.getItem(STORAGE_USER);
      return raw ? JSON.parse(raw) : null;
    } catch {
      return null;
    }
  }

  function saveSession(token, usuario) {
    localStorage.setItem(STORAGE_TOKEN, token);
    localStorage.setItem(STORAGE_USER, JSON.stringify(usuario));
  }

  function clearSession() {
    localStorage.removeItem(STORAGE_TOKEN);
    localStorage.removeItem(STORAGE_USER);
  }

  async function apiFetch(endpoint, options = {}) {
    const headers = {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    };
    const token = getToken();
    if (token) {
      headers.Authorization = `Bearer ${token}`;
    }

    let response;
    try {
      response = await fetch(`${API_BASE}${endpoint}`, {
        ...options,
        headers,
      });
    } catch {
      throw new Error("Não foi possível conectar ao servidor. Verifique se o backend Flask está em execução.");
    }

    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      throw new Error(data.erro || "Ocorreu um erro ao processar a solicitação.");
    }
    return data;
  }

  function escapeHtml(value) {
    return String(value ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function formatDateTime(isoStr) {
    if (!isoStr) return "—";
    const normalized = isoStr.includes("T") ? isoStr : isoStr.replace(" ", "T");
    const date = new Date(normalized);
    if (Number.isNaN(date.getTime())) return isoStr;
    return date.toLocaleString("pt-BR", {
      day: "2-digit",
      month: "2-digit",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  }

  function formatQty(valor, unidade) {
    const num = Number(valor);
    const formatted = Number.isInteger(num)
      ? String(num)
      : num.toLocaleString("pt-BR", { maximumFractionDigits: 2 });
    return `${formatted} ${unidade}`;
  }

  function showFeedback(bannerEl, textEl, iconEl, message, type = "success") {
    if (!bannerEl || !textEl) return;
    bannerEl.classList.remove("feedback-banner--success", "feedback-banner--error", "show");
    bannerEl.classList.add(
      type === "error" ? "feedback-banner--error" : "feedback-banner--success",
      "show"
    );
    textEl.textContent = message;
    if (iconEl) {
      iconEl.textContent = type === "error" ? "!" : "✓";
      iconEl.style.background = type === "error" ? "#b92020" : "#2f8f47";
    }
  }

  function hideFeedback(bannerEl) {
    if (bannerEl) bannerEl.classList.remove("show");
  }

  /* =========================================================
     SHELL COMPARTILHADO (SIDEBAR, TOPBAR, LOGOUT)
     ========================================================= */
  function initSharedShell() {
    const user = getSavedUser() || { nome: "Administrador", perfil: "Administrador" };
    const displayEl = document.getElementById("userDisplayName");
    const dropdownNameEl = document.getElementById("dropdownUserName");
    const dropdownRoleEl = document.getElementById("dropdownUserRole");

    if (displayEl) displayEl.textContent = user.nome || "Administrador";
    if (dropdownNameEl) dropdownNameEl.textContent = user.nome || "Administrador";
    if (dropdownRoleEl) dropdownRoleEl.textContent = `Perfil: ${user.perfil || "Administrador"}`;

    const userMenuBtn = document.getElementById("userMenuBtn");
    const userDropdown = document.getElementById("userDropdown");
    if (userMenuBtn && userDropdown) {
      userMenuBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        userDropdown.classList.toggle("open");
      });
      document.addEventListener("click", () => userDropdown.classList.remove("open"));
    }

    const handleLogout = async (e) => {
      e.preventDefault();
      try {
        await apiFetch("/auth/logout", { method: "POST" });
      } catch {
        // Ignora erro de rede ao sair
      }
      clearSession();
      window.location.href = "index.html";
    };

    const logoutLink = document.getElementById("logoutLink");
    const dropdownLogoutBtn = document.getElementById("dropdownLogoutBtn");
    if (logoutLink) logoutLink.addEventListener("click", handleLogout);
    if (dropdownLogoutBtn) dropdownLogoutBtn.addEventListener("click", handleLogout);

    // Sidebar responsiva (mobile)
    const mobileMenuBtn = document.getElementById("mobileMenuBtn");
    const sidebar = document.getElementById("sidebar");
    const sidebarOverlay = document.getElementById("sidebarOverlay");
    if (mobileMenuBtn && sidebar && sidebarOverlay) {
      const closeSidebar = () => {
        sidebar.classList.remove("open");
        sidebarOverlay.classList.remove("open");
      };
      mobileMenuBtn.addEventListener("click", () => {
        sidebar.classList.toggle("open");
        sidebarOverlay.classList.toggle("open");
      });
      sidebarOverlay.addEventListener("click", closeSidebar);
    }
  }

  /* =========================================================
     PÁGINA: LOGIN (index.html)
     ========================================================= */
  function initLoginPage() {
    const form = document.getElementById("loginForm");
    const usernameInput = document.getElementById("loginUsername");
    const passwordInput = document.getElementById("loginPassword");
    const toggleBtn = document.getElementById("togglePasswordBtn");
    const errorEl = document.getElementById("loginError");
    const submitBtn = document.getElementById("loginSubmitBtn");

    if (toggleBtn && passwordInput) {
      toggleBtn.addEventListener("click", () => {
        const isPass = passwordInput.type === "password";
        passwordInput.type = isPass ? "text" : "password";
      });
    }

    if (!form) return;

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      errorEl.classList.remove("show");

      const username = usernameInput.value.trim();
      const senha = passwordInput.value;

      if (!username || !senha) {
        errorEl.textContent = "Informe seu usuário e senha para acessar o sistema.";
        errorEl.classList.add("show");
        return;
      }

      submitBtn.disabled = true;
      try {
        const data = await apiFetch("/auth/login", {
          method: "POST",
          body: JSON.stringify({ username, senha }),
        });
        saveSession(data.token, data.usuario);
        window.location.href = "estoque.html";
      } catch (err) {
        errorEl.textContent = err.message;
        errorEl.classList.add("show");
      } finally {
        submitBtn.disabled = false;
      }
    });
  }

  /* =========================================================
     PÁGINA: CONSULTA DE ESTOQUE (estoque.html)
     ========================================================= */
  function initEstoquePage() {
    initSharedShell();

    const tableBody = document.getElementById("stockTableBody");
    const searchInput = document.getElementById("stockSearchInput");
    const categoryFilter = document.getElementById("stockCategoryFilter");
    const statusFilter = document.getElementById("stockStatusFilter");
    const refreshBtn = document.getElementById("refreshStockBtn");
    const exportCsvBtn = document.getElementById("exportStockCsvBtn");

    const kpiTotal = document.getElementById("kpiTotal");
    const kpiNormal = document.getElementById("kpiNormal");
    const kpiLow = document.getElementById("kpiLow");

    const alertBanner = document.getElementById("lowStockAlertBanner");
    const alertText = document.getElementById("lowStockAlertText");

    // Modal
    const modal = document.getElementById("productDetailModal");
    const closeModalBtn = document.getElementById("closeModalBtn");
    const modalTitle = document.getElementById("modalProductTitle");
    const modalDetailGrid = document.getElementById("modalDetailGrid");
    const modalHistoryList = document.getElementById("modalHistoryList");
    const modalFeedback = document.getElementById("modalFeedback");
    const modalFeedbackText = document.getElementById("modalFeedbackText");
    const editForm = document.getElementById("editProductForm");
    const deleteBtn = document.getElementById("deleteProductBtn");
    const goToMovementLink = document.getElementById("goToMovementLink");

    let currentModalProductId = null;

    async function loadStock() {
      const params = new URLSearchParams();
      if (searchInput.value.trim()) params.set("busca", searchInput.value.trim());
      if (categoryFilter.value) params.set("categoria", categoryFilter.value);
      if (statusFilter.value) params.set("status", statusFilter.value);

      try {
        const data = await apiFetch(`/estoque?${params.toString()}`);

        // Atualiza KPIs
        kpiTotal.textContent = data.resumo.total_produtos;
        kpiNormal.textContent = data.resumo.estoque_normal;
        kpiLow.textContent = data.resumo.estoque_baixo;

        // Atualiza opções de categoria mantendo seleção atual
        const selectedCat = categoryFilter.value;
        categoryFilter.innerHTML =
          '<option value="">Todas as categorias</option>' +
          data.categorias
            .map(
              (cat) =>
                `<option value="${escapeHtml(cat)}" ${cat === selectedCat ? "selected" : ""}>${escapeHtml(cat)}</option>`
            )
            .join("");

        // Renderiza tabela
        if (!data.itens.length) {
          tableBody.innerHTML =
            '<tr><td colspan="6" class="empty-state">Nenhum produto encontrado com os filtros aplicados.</td></tr>';
        } else {
          tableBody.innerHTML = data.itens
            .map((item) => {
              const isLow = item.status === "baixo";
              const statusHtml = isLow
                ? `<span class="status-pill status-pill--low">
                     <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor"><path d="M1 21h22L12 2 1 21zm12-3h-2v-2h2v2zm0-4h-2v-4h2v4z"/></svg>
                     Estoque Baixo
                   </span>`
                : `<span class="status-pill status-pill--normal">
                     <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"/></svg>
                     Normal
                   </span>`;

              return `
                <tr class="${isLow ? "row-low-stock" : ""}">
                  <td class="product-name">${escapeHtml(item.nome)}</td>
                  <td>${escapeHtml(item.categoria)}</td>
                  <td>${escapeHtml(formatQty(item.quantidade, item.unidade))}</td>
                  <td>${escapeHtml(formatQty(item.estoque_minimo, item.unidade))}</td>
                  <td>${statusHtml}</td>
                  <td>
                    <button type="button" class="btn-detalhes" data-product-id="${item.id}">
                      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1">
                        <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/>
                        <circle cx="12" cy="12" r="3"/>
                      </svg>
                      Detalhes
                    </button>
                  </td>
                </tr>
              `;
            })
            .join("");
        }

        // Banner de alertas de estoque baixo
        if (data.alertas && data.alertas.length > 0) {
          alertBanner.style.display = "flex";
          if (data.alertas.length === 1) {
            const p = data.alertas[0];
            alertText.innerHTML = `O produto <strong>${escapeHtml(p.nome)}</strong> está com estoque abaixo do mínimo (${escapeHtml(formatQty(p.quantidade, p.unidade))} de ${escapeHtml(formatQty(p.estoque_minimo, p.unidade))}).`;
          } else {
            const nomes = data.alertas.map((p) => `<strong>${escapeHtml(p.nome)}</strong>`);
            const ultimo = nomes.pop();
            alertText.innerHTML = `Os produtos ${nomes.join(", ")} e ${ultimo} estão com estoque abaixo do mínimo.`;
          }
        } else {
          alertBanner.style.display = "none";
        }
      } catch (err) {
        tableBody.innerHTML = `<tr><td colspan="6" class="empty-state" style="color:#a51d1d;">${escapeHtml(err.message)}</td></tr>`;
      }
    }

    async function openProductModal(productId) {
      currentModalProductId = productId;
      hideFeedback(modalFeedback);

      try {
        const data = await apiFetch(`/produtos/${productId}`);
        const p = data.produto;

        modalTitle.textContent = p.nome;
        modalDetailGrid.innerHTML = `
          <div class="detail-item">
            <span>Categoria</span>
            <strong>${escapeHtml(p.categoria)}</strong>
          </div>
          <div class="detail-item">
            <span>Status</span>
            <strong>${escapeHtml(p.status_label)}</strong>
          </div>
          <div class="detail-item">
            <span>Quantidade Atual</span>
            <strong>${escapeHtml(formatQty(p.quantidade, p.unidade))}</strong>
          </div>
          <div class="detail-item">
            <span>Estoque Mínimo</span>
            <strong>${escapeHtml(formatQty(p.estoque_minimo, p.unidade))}</strong>
          </div>
        `;

        document.getElementById("editProductId").value = p.id;
        document.getElementById("editProductName").value = p.nome;
        document.getElementById("editProductCategory").value = p.categoria;
        document.getElementById("editProductUnit").value = p.unidade;
        document.getElementById("editProductMin").value = p.estoque_minimo;

        goToMovementLink.href = `movimentacoes.html?produto=${p.id}`;

        if (!data.movimentacoes.length) {
          modalHistoryList.innerHTML =
            '<div class="mini-history-item"><span>Nenhuma movimentação registrada ainda.</span></div>';
        } else {
          modalHistoryList.innerHTML = data.movimentacoes
            .map(
              (m) => `
                <div class="mini-history-item">
                  <div>
                    <span class="status-pill ${m.tipo === "entrada" ? "status-pill--entrada" : "status-pill--saida"}" style="padding:3px 10px;font-size:0.76rem;">
                      ${m.tipo === "entrada" ? "+ Entrada" : "- Saída"}
                    </span>
                    <strong style="margin-left:8px;">${escapeHtml(formatQty(m.quantidade, p.unidade))}</strong>
                    <div style="font-size:0.78rem;color:#607265;margin-top:3px;">${escapeHtml(m.observacao || "Sem observação")}</div>
                  </div>
                  <div style="text-align:right;font-size:0.76rem;color:#607265;white-space:nowrap;">
                    <div>${escapeHtml(formatDateTime(m.criado_em))}</div>
                    <div>${escapeHtml(m.usuario)}</div>
                  </div>
                </div>
              `
            )
            .join("");
        }

        modal.classList.add("open");
      } catch (err) {
        alert(err.message);
      }
    }

    function closeModal() {
      modal.classList.remove("open");
      currentModalProductId = null;
    }

    tableBody.addEventListener("click", (e) => {
      const btn = e.target.closest(".btn-detalhes");
      if (btn) {
        openProductModal(btn.dataset.productId);
      }
    });

    closeModalBtn.addEventListener("click", closeModal);
    modal.addEventListener("click", (e) => {
      if (e.target === modal) closeModal();
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && modal.classList.contains("open")) {
        closeModal();
      }
    });

    editForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      if (!currentModalProductId) return;

      const payload = {
        nome: document.getElementById("editProductName").value.trim(),
        categoria: document.getElementById("editProductCategory").value,
        unidade: document.getElementById("editProductUnit").value,
        estoque_minimo: document.getElementById("editProductMin").value,
      };

      try {
        await apiFetch(`/produtos/${currentModalProductId}`, {
          method: "PUT",
          body: JSON.stringify(payload),
        });
        await loadStock();
        await openProductModal(currentModalProductId);
        showFeedback(modalFeedback, modalFeedbackText, null, "Alterações salvas com sucesso!", "success");
      } catch (err) {
        showFeedback(modalFeedback, modalFeedbackText, null, err.message, "error");
      }
    });

    deleteBtn.addEventListener("click", async () => {
      if (!currentModalProductId) return;
      if (!window.confirm("Tem certeza que deseja excluir este produto e seu histórico?")) return;

      try {
        await apiFetch(`/produtos/${currentModalProductId}`, { method: "DELETE" });
        closeModal();
        await loadStock();
      } catch (err) {
        showFeedback(modalFeedback, modalFeedbackText, null, err.message, "error");
      }
    });

    let debounceTimer = null;
    searchInput.addEventListener("input", () => {
      clearTimeout(debounceTimer);
      debounceTimer = setTimeout(loadStock, 220);
    });
    categoryFilter.addEventListener("change", loadStock);
    statusFilter.addEventListener("change", loadStock);
    refreshBtn.addEventListener("click", loadStock);

    if (exportCsvBtn) {
      exportCsvBtn.addEventListener("click", () => {
        const params = new URLSearchParams();
        if (searchInput.value.trim()) params.set("busca", searchInput.value.trim());
        if (categoryFilter.value) params.set("categoria", categoryFilter.value);
        if (statusFilter.value) params.set("status", statusFilter.value);
        const query = params.toString();
        window.location.href = `${API_BASE}/estoque/exportar${query ? `?${query}` : ""}`;
      });
    }

    loadStock();
  }

  /* =========================================================
     PÁGINA: CADASTRO DE PRODUTO (produtos.html)
     ========================================================= */
  function initProdutosPage() {
    initSharedShell();

    const form = document.getElementById("productForm");
    const nomeInput = document.getElementById("produtoNome");
    const categoriaSelect = document.getElementById("produtoCategoria");
    const quantidadeInput = document.getElementById("produtoQuantidade");
    const unidadeSelect = document.getElementById("produtoUnidade");
    const minimoInput = document.getElementById("produtoMinimo");
    const obsInput = document.getElementById("produtoObs");
    const saveBtn = document.getElementById("saveProductBtn");
    const datalist = document.getElementById("existingProductsList");

    const feedbackBanner = document.getElementById("productFeedback");
    const feedbackText = document.getElementById("productFeedbackText");
    const feedbackIcon = document.getElementById("productFeedbackIcon");
    const closeFeedbackBtn = document.getElementById("closeProductFeedback");

    let produtosCache = [];

    async function loadSuggestions() {
      try {
        const data = await apiFetch("/produtos");
        produtosCache = data.produtos || [];
        datalist.innerHTML = produtosCache
          .map((p) => `<option value="${escapeHtml(p.nome)}"></option>`)
          .join("");
      } catch {
        // Silencioso
      }
    }

    // Se o usuário digitar um produto existente, preenche categoria, unidade e mínimo automaticamente
    nomeInput.addEventListener("change", () => {
      const match = produtosCache.find(
        (p) => p.nome.toLowerCase() === nomeInput.value.trim().toLowerCase()
      );
      if (match) {
        categoriaSelect.value = match.categoria;
        unidadeSelect.value = match.unidade;
        minimoInput.value = match.estoque_minimo;
      }
    });

    closeFeedbackBtn.addEventListener("click", () => hideFeedback(feedbackBanner));

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      hideFeedback(feedbackBanner);

      const tipoRadio = form.querySelector('input[name="tipo_movimentacao"]:checked');
      const payload = {
        nome: nomeInput.value.trim(),
        categoria: categoriaSelect.value,
        quantidade: quantidadeInput.value,
        unidade: unidadeSelect.value,
        estoque_minimo: minimoInput.value,
        observacao: obsInput.value.trim(),
        tipo_movimentacao: tipoRadio ? tipoRadio.value : "entrada",
      };

      if (!payload.nome) {
        showFeedback(feedbackBanner, feedbackText, feedbackIcon, "Informe o nome do produto.", "error");
        nomeInput.focus();
        return;
      }
      if (!payload.quantidade || Number(payload.quantidade) <= 0) {
        showFeedback(feedbackBanner, feedbackText, feedbackIcon, "A quantidade deve ser um número válido maior que zero.", "error");
        quantidadeInput.focus();
        return;
      }
      if (payload.estoque_minimo === "" || Number(payload.estoque_minimo) < 0) {
        showFeedback(feedbackBanner, feedbackText, feedbackIcon, "O estoque mínimo não pode ser negativo.", "error");
        minimoInput.focus();
        return;
      }

      saveBtn.disabled = true;
      try {
        const data = await apiFetch("/produtos", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        showFeedback(
          feedbackBanner,
          feedbackText,
          feedbackIcon,
          data.mensagem || "Produto cadastrado com sucesso!",
          "success"
        );
        form.reset();
        await loadSuggestions();
      } catch (err) {
        showFeedback(feedbackBanner, feedbackText, feedbackIcon, err.message, "error");
      } finally {
        saveBtn.disabled = false;
      }
    });

    loadSuggestions();
  }

  /* =========================================================
     PÁGINA: MOVIMENTAÇÕES (movimentacoes.html)
     ========================================================= */
  function initMovimentacoesPage() {
    initSharedShell();

    const form = document.getElementById("movimentacaoForm");
    const produtoSelect = document.getElementById("movProduto");
    const quantidadeInput = document.getElementById("movQuantidade");
    const obsInput = document.getElementById("movObservacao");
    const saveBtn = document.getElementById("saveMovBtn");
    const refreshBtn = document.getElementById("refreshMovBtn");

    const searchInput = document.getElementById("movSearchInput");
    const typeFilter = document.getElementById("movTypeFilter");
    const tableBody = document.getElementById("movTableBody");

    const feedbackBanner = document.getElementById("movFeedback");
    const feedbackText = document.getElementById("movFeedbackText");
    const feedbackIcon = document.getElementById("movFeedbackIcon");
    const closeFeedbackBtn = document.getElementById("closeMovFeedback");

    const urlParams = new URLSearchParams(window.location.search);
    const preselectedProductId = urlParams.get("produto");

    closeFeedbackBtn.addEventListener("click", () => hideFeedback(feedbackBanner));

    async function loadProductsOptions(keepSelection = true) {
      const currentVal = keepSelection ? produtoSelect.value || preselectedProductId : "";
      try {
        const data = await apiFetch("/produtos");
        const produtos = data.produtos || [];

        if (!produtos.length) {
          produtoSelect.innerHTML = '<option value="">Nenhum produto cadastrado</option>';
          return;
        }

        produtoSelect.innerHTML =
          '<option value="">Selecione um produto...</option>' +
          produtos
            .map(
              (p) =>
                `<option value="${p.id}" ${String(p.id) === String(currentVal) ? "selected" : ""}>
                  ${escapeHtml(p.nome)} — Atual: ${escapeHtml(formatQty(p.quantidade, p.unidade))}
                </option>`
            )
            .join("");
      } catch {
        produtoSelect.innerHTML = '<option value="">Erro ao carregar produtos</option>';
      }
    }

    async function loadHistory() {
      const params = new URLSearchParams();
      if (searchInput.value.trim()) params.set("busca", searchInput.value.trim());
      if (typeFilter.value) params.set("tipo", typeFilter.value);

      try {
        const data = await apiFetch(`/movimentacoes?${params.toString()}`);
        const lista = data.movimentacoes || [];

        if (!lista.length) {
          tableBody.innerHTML =
            '<tr><td colspan="6" class="empty-state">Nenhuma movimentação encontrada.</td></tr>';
          return;
        }

        tableBody.innerHTML = lista
          .map((m) => {
            const isEntrada = m.tipo === "entrada";
            const badge = isEntrada
              ? '<span class="status-pill status-pill--entrada">+ Entrada</span>'
              : '<span class="status-pill status-pill--saida">- Saída</span>';

            return `
              <tr>
                <td>${escapeHtml(formatDateTime(m.criado_em))}</td>
                <td class="product-name">${escapeHtml(m.produto_nome)}</td>
                <td>${badge}</td>
                <td>${escapeHtml(formatQty(m.quantidade, m.produto_unidade))}</td>
                <td>${escapeHtml(m.observacao || "—")}</td>
                <td>${escapeHtml(m.usuario || "Administrador")}</td>
              </tr>
            `;
          })
          .join("");
      } catch (err) {
        tableBody.innerHTML = `<tr><td colspan="6" class="empty-state" style="color:#a51d1d;">${escapeHtml(err.message)}</td></tr>`;
      }
    }

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      hideFeedback(feedbackBanner);

      const tipoRadio = form.querySelector('input[name="mov_tipo"]:checked');
      const payload = {
        produto_id: produtoSelect.value,
        tipo: tipoRadio ? tipoRadio.value : "entrada",
        quantidade: quantidadeInput.value,
        observacao: obsInput.value.trim(),
      };

      if (!payload.produto_id) {
        showFeedback(feedbackBanner, feedbackText, feedbackIcon, "Selecione um produto.", "error");
        return;
      }
      if (!payload.quantidade || Number(payload.quantidade) <= 0) {
        showFeedback(feedbackBanner, feedbackText, feedbackIcon, "Informe uma quantidade válida maior que zero.", "error");
        return;
      }

      saveBtn.disabled = true;
      try {
        const data = await apiFetch("/movimentacoes", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        showFeedback(
          feedbackBanner,
          feedbackText,
          feedbackIcon,
          `${data.mensagem} Novo saldo de ${data.produto.nome}: ${formatQty(data.produto.quantidade, data.produto.unidade)}.`,
          "success"
        );
        quantidadeInput.value = "";
        obsInput.value = "";
        await Promise.all([loadProductsOptions(true), loadHistory()]);
      } catch (err) {
        showFeedback(feedbackBanner, feedbackText, feedbackIcon, err.message, "error");
      } finally {
        saveBtn.disabled = false;
      }
    });

    let debounceTimer = null;
    searchInput.addEventListener("input", () => {
      clearTimeout(debounceTimer);
      debounceTimer = setTimeout(loadHistory, 220);
    });
    typeFilter.addEventListener("change", loadHistory);
    refreshBtn.addEventListener("click", () => {
      loadProductsOptions(true);
      loadHistory();
    });

    loadProductsOptions(true);
    loadHistory();
  }

  /* =========================================================
     INICIALIZAÇÃO POR PÁGINA
     ========================================================= */
  document.addEventListener("DOMContentLoaded", () => {
    initAccessibilityControls();
    const page = document.body.dataset.page;
    if (page === "login") initLoginPage();
    if (page === "estoque") initEstoquePage();
    if (page === "produtos") initProdutosPage();
    if (page === "movimentacoes") initMovimentacoesPage();
  });
})();
