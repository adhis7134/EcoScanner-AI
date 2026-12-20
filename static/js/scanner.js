(() => {
    "use strict";

    // Elemen DOM utama
    const bodyEl = document.body;
    const tabCamera = document.getElementById("tab-camera");
    const tabUpload = document.getElementById("tab-upload");
    const videoEl = document.getElementById("camera-video");
    const uploadImgEl = document.getElementById("upload-preview");
    const canvasEl = document.getElementById("overlay-canvas");
    const ctx = canvasEl.getContext("2d");

    const viewportPlaceholder = document.getElementById("viewport-placeholder");
    const placeholderTitle = document.getElementById("placeholder-title");
    const placeholderDesc = document.getElementById("placeholder-desc");
    const btnOpenLocalhost = document.getElementById("btn-open-localhost");
    const uploadDropzone = document.getElementById("upload-dropzone");
    const fileInput = document.getElementById("file-input");
    const pausedBanner = document.getElementById("paused-banner");

    const cameraToolbar = document.getElementById("camera-toolbar");
    const uploadToolbar = document.getElementById("upload-toolbar");
    const uploadFileName = document.getElementById("upload-file-name");

    const btnQuickStart = document.getElementById("btn-quick-start");
    const btnToggleCamera = document.getElementById("btn-toggle-camera");
    const btnPauseScan = document.getElementById("btn-pause-scan");
    const btnSwitchFacing = document.getElementById("btn-switch-facing");
    const cameraSelect = document.getElementById("camera-select");
    const chkMirror = document.getElementById("chk-mirror");

    const btnChooseFile = document.getElementById("btn-choose-file");
    const btnUploadAnother = document.getElementById("btn-upload-another");
    const btnRescanUpload = document.getElementById("btn-rescan-upload");

    const confSlider = document.getElementById("conf-slider");
    const confValue = document.getElementById("conf-value");
    const presetChips = document.querySelectorAll(".preset-chip");
    const intervalSelect = document.getElementById("interval-select");
    const chkFilterNonWaste = document.getElementById("chk-filter-non-waste");

    const fpsPill = document.getElementById("fps-pill");
    const dominantPill = document.getElementById("dominant-pill");
    const currentCount = document.getElementById("current-count");
    const detectionsList = document.getElementById("detections-list");

    const statTotal = document.getElementById("stat-total");
    const statOrganik = document.getElementById("stat-organik");
    const statAnorganik = document.getElementById("stat-anorganik");
    const subcatBreakdown = document.getElementById("subcat-breakdown");
    const historyList = document.getElementById("history-list");

    const btnResetStats = document.getElementById("btn-reset-stats");
    const btnExportCsv = document.getElementById("btn-export-csv");
    const btnCloseNotice = document.getElementById("btn-close-notice");
    const demoNotice = document.getElementById("demo-notice");

    const btnOpenClasses = document.getElementById("btn-open-classes");
    const btnCloseModal = document.getElementById("btn-close-modal");
    const classesModal = document.getElementById("classes-modal");
    const classesModalBody = document.getElementById("classes-modal-body");

    const mitigationStatusPill = document.getElementById("mitigation-status-pill");
    const btnClearMitigation = document.getElementById("btn-clear-mitigation");
    const mitigationTabs = document.getElementById("mitigation-tabs");
    const mitigationContent = document.getElementById("mitigation-content");

    // Canvas offscreen untuk capture frame kamera
    const captureCanvas = document.createElement("canvas");
    const captureCtx = captureCanvas.getContext("2d");

    // State aplikasi
    const state = {
        mode: "camera", // "camera" | "upload"
        stream: null,
        cameraActive: false,
        scanPaused: false,
        isDetecting: false,
        facingMode: "environment", // "environment" | "user"
        selectedDeviceId: "",
        loopTimerId: null,
        uploadedFile: null,
        lastDetections: null,
        activeMitigationList: [],
        selectedMitigationIndex: 0,
        mitigationIsStale: false,
        stats: {
            total: 0,
            organik: 0,
            anorganik: 0,
            subcategories: {},
        },
        history: [],
        lastLoggedAt: new Map(), // key: label_id|category -> timestamp
    };

    const HISTORY_COOLDOWN_MS = 3000;
    const MAX_CAPTURE_WIDTH = 640;

    function getConfThreshold() {
        return parseFloat(confSlider.value) || 0.20;
    }

    function getIncludeNonWaste() {
        return chkFilterNonWaste ? !chkFilterNonWaste.checked : false;
    }

    function setThemeByCategory(dominantCategory) {
        dominantPill.classList.remove("is-organik", "is-anorganik");
        if (dominantCategory === "Organik") {
            bodyEl.dataset.themeState = "organik";
            dominantPill.textContent = "Dominan: ORGANIK";
            dominantPill.classList.add("is-organik");
        } else if (dominantCategory === "Anorganik") {
            bodyEl.dataset.themeState = "anorganik";
            dominantPill.textContent = "Dominan: ANORGANIK";
            dominantPill.classList.add("is-anorganik");
        } else {
            bodyEl.dataset.themeState = "idle";
            dominantPill.textContent = state.cameraActive ? "Memindai..." : "Siap Memindai";
        }
    }

    function resizeOverlayCanvas() {
        const rect = canvasEl.parentElement.getBoundingClientRect();
        const dpr = window.devicePixelRatio || 1;
        canvasEl.width = Math.max(1, Math.round(rect.width * dpr));
        canvasEl.height = Math.max(1, Math.round(rect.height * dpr));
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    function computeContainedRect(containerW, containerH, mediaW, mediaH) {
        if (!mediaW || !mediaH) {
            return { x: 0, y: 0, w: containerW, h: containerH };
        }
        const containerRatio = containerW / containerH;
        const mediaRatio = mediaW / mediaH;
        if (mediaRatio > containerRatio) {
            const w = containerW;
            const h = w / mediaRatio;
            return { x: 0, y: (containerH - h) / 2, w, h };
        }
        const h = containerH;
        const w = h * mediaRatio;
        return { x: (containerW - w) / 2, y: 0, w, h };
    }

    function clearOverlay() {
        const rect = canvasEl.parentElement.getBoundingClientRect();
        ctx.clearRect(0, 0, rect.width, rect.height);
    }

    function drawRoundedRect(context, x, y, w, h, radius) {
        const r = Math.min(radius, w / 2, h / 2);
        context.beginPath();
        context.moveTo(x + r, y);
        context.arcTo(x + w, y, x + w, y + h, r);
        context.arcTo(x + w, y + h, x, y + h, r);
        context.arcTo(x, y + h, x, y, r);
        context.arcTo(x, y, x + w, y, r);
        context.closePath();
    }

    function drawDetections(payload) {
        resizeOverlayCanvas();
        const containerRect = canvasEl.parentElement.getBoundingClientRect();
        ctx.clearRect(0, 0, containerRect.width, containerRect.height);

        if (!payload || !Array.isArray(payload.detections) || payload.detections.length === 0) {
            return;
        }

        const mediaW = payload.image_width || 640;
        const mediaH = payload.image_height || 480;
        const boxArea = computeContainedRect(containerRect.width, containerRect.height, mediaW, mediaH);
        const scaleX = boxArea.w / mediaW;
        const scaleY = boxArea.h / mediaH;
        const isMirrored = state.mode === "camera" && chkMirror.checked;

        for (const item of payload.detections) {
            const [rawX1, rawY1, rawX2, rawY2] = item.bbox;
            let x1 = boxArea.x + rawX1 * scaleX;
            let x2 = boxArea.x + rawX2 * scaleX;
            const y1 = boxArea.y + rawY1 * scaleY;
            const y2 = boxArea.y + rawY2 * scaleY;

            if (isMirrored) {
                const mirroredX1 = boxArea.x + (mediaW - rawX2) * scaleX;
                const mirroredX2 = boxArea.x + (mediaW - rawX1) * scaleX;
                x1 = mirroredX1;
                x2 = mirroredX2;
            }

            const w = Math.max(4, x2 - x1);
            const h = Math.max(4, y2 - y1);
            const strokeColor = item.color || (item.category === "Organik" ? "#22c55e" : "#f97316");

            // Bounding box transparan + garis luar tegas
            ctx.save();
            ctx.lineWidth = 2.5;
            ctx.strokeStyle = strokeColor;
            ctx.fillStyle = item.category === "Organik" ? "rgba(34, 197, 94, 0.12)" : "rgba(249, 115, 22, 0.12)";
            drawRoundedRect(ctx, x1, y1, w, h, 8);
            ctx.fill();
            ctx.stroke();

            // Label pill di atas bounding box
            const tagText = `${item.label_id} · ${item.category} (${item.confidence_pct}%)`;
            ctx.font = "600 12px Inter, sans-serif";
            const textWidth = ctx.measureText(tagText).width;
            const pillW = textWidth + 16;
            const pillH = 24;
            const pillX = Math.max(4, Math.min(containerRect.width - pillW - 4, x1));
            const pillY = y1 >= pillH + 6 ? y1 - pillH - 4 : y1 + 4;

            ctx.fillStyle = strokeColor;
            drawRoundedRect(ctx, pillX, pillY, pillW, pillH, 6);
            ctx.fill();

            ctx.fillStyle = "#04120a";
            ctx.textBaseline = "middle";
            ctx.fillText(tagText, pillX + 8, pillY + pillH / 2);
            ctx.restore();
        }
    }

    function escapeHtml(text) {
        const div = document.createElement("div");
        div.textContent = String(text ?? "");
        return div.innerHTML;
    }

    function getRiskClass(riskLevel) {
        const lower = String(riskLevel || "").toLowerCase();
        if (lower.includes("berbahaya") || lower.includes("tajam") || lower.includes("b3")) {
            return "risk-danger";
        }
        if (lower.includes("kehati")) {
            return "risk-caution";
        }
        return "risk-aman";
    }

    function renderMitigationSpotlight() {
        const items = state.activeMitigationList;
        if (!items || items.length === 0) {
            mitigationStatusPill.textContent = "Menunggu Scan";
            btnClearMitigation.classList.add("hidden");
            mitigationTabs.classList.add("hidden");
            mitigationTabs.innerHTML = "";
            mitigationContent.innerHTML = `
                <div class="empty-state">
                    Arahkan kamera ke sampah atau unggah gambar untuk melihat rekomendasi tong sampah, tingkat risiko, dan langkah mitigasinya.
                </div>
            `;
            return;
        }

        const safeIdx = Math.max(0, Math.min(state.selectedMitigationIndex, items.length - 1));
        const item = items[safeIdx];
        mitigationStatusPill.textContent = state.mitigationIsStale ? "Hasil Scan Terakhir" : "Deteksi Aktif";
        btnClearMitigation.classList.remove("hidden");

        if (items.length > 1) {
            mitigationTabs.classList.remove("hidden");
            mitigationTabs.innerHTML = items
                .map(
                    (det, idx) => `
                    <button type="button" class="mitigation-tab-btn ${idx === safeIdx ? "active" : ""}" data-mit-idx="${idx}">
                        ${escapeHtml(det.label_id)} (${det.confidence_pct}%)
                    </button>
                `
                )
                .join("");
        } else {
            mitigationTabs.classList.add("hidden");
            mitigationTabs.innerHTML = "";
        }

        const isOrg = item.category === "Organik";
        const catCls = isOrg ? "is-organik" : "is-anorganik";
        const riskCls = getRiskClass(item.risk_level);
        const steps = Array.isArray(item.mitigation_steps) && item.mitigation_steps.length > 0
            ? item.mitigation_steps
            : [item.tip || "Pisahkan sesuai kategori sampah."];

        mitigationContent.innerHTML = `
            <div class="mitigation-box">
                <div class="mitigation-box-header">
                    <div>
                        <div class="mitigation-object-title">${escapeHtml(item.label_id)}</div>
                        <div class="detection-raw">${escapeHtml(item.sub_category)} · Kelas model: ${escapeHtml(item.label)}</div>
                    </div>
                    <span class="cat-badge ${catCls}">${escapeHtml(item.category)}</span>
                </div>
                <div class="detection-badges">
                    <span class="bin-pill">
                        <span class="bin-dot" style="background: ${escapeHtml(item.bin_hex || "#94a3b8")};"></span>
                        ${escapeHtml(item.bin_label || "Tong Sesuai Kategori")}
                    </span>
                    <span class="risk-pill ${riskCls}">
                        Risiko: ${escapeHtml(item.risk_level || "Aman")}
                    </span>
                </div>
                <ol class="mitigation-steps">
                    ${steps
                        .map(
                            (step, idx) => `
                        <li class="mitigation-step-item">
                            <span class="step-num">${idx + 1}</span>
                            <span>${escapeHtml(step)}</span>
                        </li>
                    `
                        )
                        .join("")}
                </ol>
                <div class="mitigation-eco-footer">
                    <span>Rekomendasi Pengolahan: <strong>${escapeHtml(item.eco_action || "Pemilahan & Daur Ulang")}</strong></span>
                </div>
            </div>
        `;
    }

    function renderDetectionCards(payload) {
        const detections = payload?.detections || [];
        currentCount.textContent = `${detections.length} objek`;

        if (detections.length === 0) {
            detectionsList.innerHTML = `<div class="empty-state">Tidak ada objek di atas threshold ${(getConfThreshold() * 100).toFixed(0)}%.</div>`;
            return;
        }

        detectionsList.innerHTML = detections
            .map((item, idx) => {
                const isOrg = item.category === "Organik";
                const cls = isOrg ? "is-organik" : "is-anorganik";
                const fillColor = isOrg ? "#22c55e" : "#f97316";
                const riskCls = getRiskClass(item.risk_level);
                const selectedCls = !state.mitigationIsStale && idx === state.selectedMitigationIndex ? "is-selected" : "";
                return `
                    <article class="detection-item ${cls} ${selectedCls}" data-det-idx="${idx}" title="Klik untuk melihat langkah mitigasi lengkap">
                        <div class="detection-top">
                            <div>
                                <div class="detection-title">${escapeHtml(item.label_id)}</div>
                                <div class="detection-raw">Kelas model: ${escapeHtml(item.label)}</div>
                            </div>
                            <span class="cat-badge ${cls}">${escapeHtml(item.category)}</span>
                        </div>
                        <div class="detection-badges">
                            <span class="bin-pill">
                                <span class="bin-dot" style="background: ${escapeHtml(item.bin_hex || "#94a3b8")};"></span>
                                ${escapeHtml(item.bin_label || "Tong Terpilah")}
                            </span>
                            <span class="risk-pill ${riskCls}">${escapeHtml(item.risk_level || "Aman")}</span>
                        </div>
                        <div class="detection-meta">
                            <span>${escapeHtml(item.sub_category)}</span>
                            <strong>${item.confidence_pct}%</strong>
                        </div>
                        <div class="conf-bar">
                            <div class="conf-bar-fill" style="width: ${Math.min(100, item.confidence_pct)}%; background: ${fillColor};"></div>
                        </div>
                        <p class="detection-tip">${escapeHtml(item.tip)}</p>
                    </article>
                `;
            })
            .join("");
    }

    function updateSessionStats(detections) {
        if (!Array.isArray(detections) || detections.length === 0) return;

        const now = Date.now();
        let addedAny = false;

        for (const item of detections) {
            const dedupKey = `${item.label_id}|${item.category}`;
            const lastTime = state.lastLoggedAt.get(dedupKey) || 0;
            if (now - lastTime < HISTORY_COOLDOWN_MS) {
                continue;
            }
            state.lastLoggedAt.set(dedupKey, now);
            addedAny = true;

            state.stats.total += 1;
            if (item.category === "Organik") {
                state.stats.organik += 1;
            } else {
                state.stats.anorganik += 1;
            }
            state.stats.subcategories[item.sub_category] =
                (state.stats.subcategories[item.sub_category] || 0) + 1;

            state.history.unshift({
                time: new Date().toLocaleTimeString("id-ID", { hour12: false }),
                label_id: item.label_id,
                raw_label: item.label,
                category: item.category,
                sub_category: item.sub_category,
                bin_label: item.bin_label || "-",
                risk_level: item.risk_level || "Aman",
                confidence_pct: item.confidence_pct,
                color: item.color,
            });
        }

        if (state.history.length > 50) {
            state.history.length = 50;
        }

        if (addedAny) {
            renderStatsAndHistory();
        }
    }

    function renderStatsAndHistory() {
        statTotal.textContent = String(state.stats.total);
        statOrganik.textContent = String(state.stats.organik);
        statAnorganik.textContent = String(state.stats.anorganik);

        const subEntries = Object.entries(state.stats.subcategories).sort((a, b) => b[1] - a[1]);
        subcatBreakdown.innerHTML = subEntries
            .map(([name, count]) => `<span class="subcat-chip">${escapeHtml(name)}: <strong>${count}</strong></span>`)
            .join("");

        if (state.history.length === 0) {
            historyList.innerHTML = `<li class="empty-state">Riwayat deteksi masih kosong.</li>`;
            return;
        }

        historyList.innerHTML = state.history
            .slice(0, 15)
            .map(
                (entry) => `
                <li class="history-row">
                    <div class="history-left">
                        <span class="history-dot" style="background: ${entry.color};"></span>
                        <span class="history-name">${escapeHtml(entry.label_id)}</span>
                    </div>
                    <div class="history-right">
                        <span>${escapeHtml(entry.category)}</span>
                        <span>${entry.confidence_pct}%</span>
                        <span>${escapeHtml(entry.time)}</span>
                    </div>
                </li>
            `
            )
            .join("");
    }

    async function sendFrameForDetection(blob) {
        const formData = new FormData();
        formData.append("image", blob, "frame.jpg");
        formData.append("conf", String(getConfThreshold()));
        formData.append("include_non_waste", String(getIncludeNonWaste()));

        const response = await fetch("/api/detect", {
            method: "POST",
            body: formData,
        });

        const data = await response.json();
        if (!response.ok || !data.success) {
            throw new Error(data.error || "Gagal memproses deteksi.");
        }
        return data;
    }

    function handleDetectionResult(payload) {
        state.lastDetections = payload;
        fpsPill.textContent = `Latensi: ${payload.inference_ms} ms`;
        setThemeByCategory(payload.summary?.dominant_category || null);
        drawDetections(payload);

        const detections = payload.detections || [];
        if (detections.length > 0) {
            state.activeMitigationList = detections;
            state.selectedMitigationIndex = 0;
            state.mitigationIsStale = false;
        } else if (state.mode === "upload") {
            state.activeMitigationList = [];
            state.selectedMitigationIndex = 0;
            state.mitigationIsStale = false;
        } else if (state.activeMitigationList.length > 0) {
            state.mitigationIsStale = true;
        }

        renderDetectionCards(payload);
        renderMitigationSpotlight();
        updateSessionStats(detections);
    }

    // --- Kamera & Loop Hands-Free ---
    async function refreshCameraDevices() {
        if (!navigator.mediaDevices?.enumerateDevices) return;
        try {
            const devices = await navigator.mediaDevices.enumerateDevices();
            const videoInputs = devices.filter((d) => d.kind === "videoinput");
            const currentVal = cameraSelect.value;

            cameraSelect.innerHTML = `<option value="">Kamera Default</option>`;
            videoInputs.forEach((device, idx) => {
                const opt = document.createElement("option");
                opt.value = device.deviceId;
                opt.textContent = device.label || `Kamera ${idx + 1}`;
                cameraSelect.appendChild(opt);
            });

            if (currentVal && [...cameraSelect.options].some((o) => o.value === currentVal)) {
                cameraSelect.value = currentVal;
            }
        } catch (err) {
            console.warn("Tidak dapat enumerasi kamera:", err);
        }
    }

    async function startCamera() {
        if (!window.isSecureContext && !["localhost", "127.0.0.1"].includes(window.location.hostname)) {
            const portSuffix = window.location.port ? `:${window.location.port}` : "";
            const localhostUrl = `http://localhost${portSuffix}${window.location.pathname}`;
            const goLocal = confirm(
                `Akses kamera diblokir browser karena Anda membuka lewat IP (${window.location.host}) tanpa HTTPS.\n\n` +
                `Buka via ${localhostUrl} sekarang agar kamera live bisa berjalan?`
            );
            if (goLocal) {
                window.location.href = localhostUrl;
            }
            return;
        }

        if (!navigator.mediaDevices?.getUserMedia) {
            alert("Browser tidak mendukung akses kamera (pastikan berjalan di localhost atau HTTPS, dan izin kamera diaktifkan).");
            return;
        }

        stopCamera();

        const videoConstraints = state.selectedDeviceId
            ? { deviceId: { exact: state.selectedDeviceId }, width: { ideal: 1280 }, height: { ideal: 720 } }
            : { facingMode: { ideal: state.facingMode }, width: { ideal: 1280 }, height: { ideal: 720 } };

        try {
            const stream = await navigator.mediaDevices.getUserMedia({ video: videoConstraints, audio: false });
            state.stream = stream;
            state.cameraActive = true;
            state.scanPaused = false;

            videoEl.srcObject = stream;
            await videoEl.play();

            videoEl.classList.remove("hidden");
            viewportPlaceholder.classList.add("hidden");
            pausedBanner.classList.add("hidden");

            chkMirror.checked = state.facingMode === "user" && !state.selectedDeviceId;
            videoEl.classList.toggle("mirrored", chkMirror.checked);

            btnToggleCamera.textContent = "Hentikan Kamera";
            btnToggleCamera.classList.remove("btn-primary");
            btnToggleCamera.classList.add("btn-danger");
            btnPauseScan.disabled = false;
            btnPauseScan.textContent = "Jeda Scan";

            await refreshCameraDevices();
            resizeOverlayCanvas();
            setThemeByCategory(null);
            scheduleNextCameraTick(150);
        } catch (err) {
            console.error(err);
            alert(`Gagal mengakses kamera: ${err.message}`);
            stopCamera();
        }
    }

    function stopCamera() {
        if (state.loopTimerId) {
            clearTimeout(state.loopTimerId);
            state.loopTimerId = null;
        }
        if (state.stream) {
            state.stream.getTracks().forEach((track) => track.stop());
            state.stream = null;
        }
        state.cameraActive = false;
        state.scanPaused = false;
        state.isDetecting = false;

        videoEl.srcObject = null;
        videoEl.classList.add("hidden");
        pausedBanner.classList.add("hidden");
        if (state.mode === "camera") {
            viewportPlaceholder.classList.remove("hidden");
        }

        btnToggleCamera.textContent = "Mulai Kamera";
        btnToggleCamera.classList.add("btn-primary");
        btnToggleCamera.classList.remove("btn-danger");
        btnPauseScan.disabled = true;
        btnPauseScan.textContent = "Jeda Scan";

        clearOverlay();
        setThemeByCategory(null);
    }

    function scheduleNextCameraTick(delayOverride = null) {
        if (!state.cameraActive || state.mode !== "camera") return;
        const intervalMs = delayOverride !== null ? delayOverride : parseInt(intervalSelect.value, 10) || 0;
        state.loopTimerId = setTimeout(runCameraScanStep, Math.max(30, intervalMs));
    }

    async function runCameraScanStep() {
        if (!state.cameraActive || state.mode !== "camera") return;
        if (state.scanPaused || state.isDetecting || videoEl.readyState < 2 || !videoEl.videoWidth) {
            scheduleNextCameraTick(200);
            return;
        }

        state.isDetecting = true;
        try {
            const scale = Math.min(1, MAX_CAPTURE_WIDTH / videoEl.videoWidth);
            const targetW = Math.round(videoEl.videoWidth * scale);
            const targetH = Math.round(videoEl.videoHeight * scale);
            captureCanvas.width = targetW;
            captureCanvas.height = targetH;
            captureCtx.drawImage(videoEl, 0, 0, targetW, targetH);

            const blob = await new Promise((resolve) => captureCanvas.toBlob(resolve, "image/jpeg", 0.82));
            if (blob && state.cameraActive && state.mode === "camera") {
                const payload = await sendFrameForDetection(blob);
                if (state.cameraActive && !state.scanPaused && state.mode === "camera") {
                    handleDetectionResult(payload);
                }
            }
        } catch (err) {
            console.warn("Error loop deteksi:", err);
        } finally {
            state.isDetecting = false;
            scheduleNextCameraTick();
        }
    }

    // --- Mode Upload Gambar ---
    async function processUploadedFile(file) {
        if (!file || !file.type.startsWith("image/")) {
            alert("Mohon pilih file gambar yang valid (JPG, PNG, WEBP).");
            return;
        }

        state.uploadedFile = file;
        uploadFileName.textContent = file.name;
        btnRescanUpload.disabled = false;

        const objectUrl = URL.createObjectURL(file);
        uploadImgEl.onload = () => {
            URL.revokeObjectURL(objectUrl);
            resizeOverlayCanvas();
            if (state.lastDetections) {
                drawDetections(state.lastDetections);
            }
        };
        uploadImgEl.src = objectUrl;
        uploadImgEl.classList.remove("hidden");
        uploadDropzone.classList.add("hidden");

        try {
            dominantPill.textContent = "Menganalisis gambar...";
            const payload = await sendFrameForDetection(file);
            handleDetectionResult(payload);
        } catch (err) {
            alert(err.message);
            setThemeByCategory(null);
        }
    }

    function switchMode(newMode) {
        if (state.mode === newMode) return;
        state.mode = newMode;

        tabCamera.classList.toggle("active", newMode === "camera");
        tabUpload.classList.toggle("active", newMode === "upload");
        tabCamera.setAttribute("aria-selected", String(newMode === "camera"));
        tabUpload.setAttribute("aria-selected", String(newMode === "upload"));

        clearOverlay();
        setThemeByCategory(null);

        if (newMode === "upload") {
            stopCamera();
            cameraToolbar.classList.add("hidden");
            uploadToolbar.classList.remove("hidden");
            viewportPlaceholder.classList.add("hidden");

            if (state.uploadedFile) {
                uploadImgEl.classList.remove("hidden");
                uploadDropzone.classList.add("hidden");
                if (state.lastDetections) drawDetections(state.lastDetections);
            } else {
                uploadImgEl.classList.add("hidden");
                uploadDropzone.classList.remove("hidden");
            }
        } else {
            uploadToolbar.classList.add("hidden");
            uploadDropzone.classList.add("hidden");
            uploadImgEl.classList.add("hidden");
            cameraToolbar.classList.remove("hidden");
            viewportPlaceholder.classList.remove("hidden");
        }
    }

    // --- Event Listeners ---
    tabCamera.addEventListener("click", () => switchMode("camera"));
    tabUpload.addEventListener("click", () => switchMode("upload"));

    btnQuickStart.addEventListener("click", startCamera);
    btnToggleCamera.addEventListener("click", () => {
        if (state.cameraActive) {
            stopCamera();
        } else {
            startCamera();
        }
    });

    btnPauseScan.addEventListener("click", () => {
        if (!state.cameraActive) return;
        state.scanPaused = !state.scanPaused;
        btnPauseScan.textContent = state.scanPaused ? "Lanjutkan Scan" : "Jeda Scan";
        pausedBanner.classList.toggle("hidden", !state.scanPaused);
    });

    btnSwitchFacing.addEventListener("click", () => {
        state.selectedDeviceId = "";
        cameraSelect.value = "";
        state.facingMode = state.facingMode === "environment" ? "user" : "environment";
        if (state.cameraActive) {
            startCamera();
        }
    });

    cameraSelect.addEventListener("change", () => {
        state.selectedDeviceId = cameraSelect.value;
        if (state.cameraActive) {
            startCamera();
        }
    });

    chkMirror.addEventListener("change", () => {
        videoEl.classList.toggle("mirrored", chkMirror.checked);
        if (state.lastDetections && state.mode === "camera") {
            drawDetections(state.lastDetections);
        }
    });

    btnChooseFile.addEventListener("click", (e) => {
        e.stopPropagation();
        fileInput.click();
    });
    uploadDropzone.addEventListener("click", () => fileInput.click());
    btnUploadAnother.addEventListener("click", () => fileInput.click());

    fileInput.addEventListener("change", () => {
        if (fileInput.files?.[0]) {
            processUploadedFile(fileInput.files[0]);
        }
    });

    uploadDropzone.addEventListener("dragover", (e) => {
        e.preventDefault();
        uploadDropzone.classList.add("drag-over");
    });
    uploadDropzone.addEventListener("dragleave", () => uploadDropzone.classList.remove("drag-over"));
    uploadDropzone.addEventListener("drop", (e) => {
        e.preventDefault();
        uploadDropzone.classList.remove("drag-over");
        const droppedFile = e.dataTransfer?.files?.[0];
        if (droppedFile) {
            processUploadedFile(droppedFile);
        }
    });

    btnRescanUpload.addEventListener("click", () => {
        if (state.uploadedFile) {
            processUploadedFile(state.uploadedFile);
        }
    });

    function syncThresholdUI(val) {
        const num = parseFloat(val);
        confSlider.value = num.toFixed(2);
        confValue.textContent = `${num.toFixed(2)} (${Math.round(num * 100)}%)`;
        presetChips.forEach((chip) => {
            chip.classList.toggle("active", Math.abs(parseFloat(chip.dataset.conf) - num) < 0.001);
        });
    }

    confSlider.addEventListener("input", () => {
        syncThresholdUI(confSlider.value);
    });

    confSlider.addEventListener("change", () => {
        if (state.mode === "upload" && state.uploadedFile) {
            processUploadedFile(state.uploadedFile);
        }
    });

    presetChips.forEach((chip) => {
        chip.addEventListener("click", () => {
            syncThresholdUI(chip.dataset.conf);
            if (state.mode === "upload" && state.uploadedFile) {
                processUploadedFile(state.uploadedFile);
            }
        });
    });

    if (chkFilterNonWaste) {
        chkFilterNonWaste.addEventListener("change", () => {
            if (state.mode === "upload" && state.uploadedFile) {
                processUploadedFile(state.uploadedFile);
            }
        });
    }

    btnResetStats.addEventListener("click", () => {
        state.stats = { total: 0, organik: 0, anorganik: 0, subcategories: {} };
        state.history = [];
        state.lastLoggedAt.clear();
        renderStatsAndHistory();
    });

    btnExportCsv.addEventListener("click", () => {
        if (state.history.length === 0) {
            alert("Belum ada riwayat deteksi untuk diekspor.");
            return;
        }
        const rows = [["Waktu", "Objek", "Kelas Model", "Kategori", "Sub-Kategori", "Rekomendasi Tong", "Risiko", "Confidence (%)"]];
        for (const h of state.history) {
            rows.push([h.time, h.label_id, h.raw_label, h.category, h.sub_category, h.bin_label || "-", h.risk_level || "Aman", h.confidence_pct]);
        }
        const csvContent = rows.map((r) => r.map((v) => `"${String(v).replaceAll('"', '""')}"`).join(",")).join("\n");
        const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
        const link = document.createElement("a");
        link.href = URL.createObjectURL(blob);
        link.download = `ecoscanner_riwayat_${new Date().toISOString().slice(0, 10)}.csv`;
        link.click();
        URL.revokeObjectURL(link.href);
    });

    detectionsList.addEventListener("click", (e) => {
        const card = e.target.closest(".detection-item[data-det-idx]");
        if (!card || !state.lastDetections?.detections?.length) return;
        const idx = parseInt(card.dataset.detIdx, 10);
        if (!Number.isNaN(idx)) {
            state.activeMitigationList = state.lastDetections.detections;
            state.selectedMitigationIndex = idx;
            state.mitigationIsStale = false;
            renderDetectionCards(state.lastDetections);
            renderMitigationSpotlight();
        }
    });

    mitigationTabs.addEventListener("click", (e) => {
        const btn = e.target.closest(".mitigation-tab-btn[data-mit-idx]");
        if (!btn) return;
        const idx = parseInt(btn.dataset.mitIdx, 10);
        if (!Number.isNaN(idx)) {
            state.selectedMitigationIndex = idx;
            renderDetectionCards(state.lastDetections);
            renderMitigationSpotlight();
        }
    });

    btnClearMitigation.addEventListener("click", () => {
        state.activeMitigationList = [];
        state.selectedMitigationIndex = 0;
        state.mitigationIsStale = false;
        renderMitigationSpotlight();
    });

    if (btnCloseNotice && demoNotice) {
        btnCloseNotice.addEventListener("click", () => demoNotice.classList.add("hidden"));
    }

    // Modal Daftar Kelas
    btnOpenClasses.addEventListener("click", async () => {
        classesModal.classList.remove("hidden");
        try {
            const res = await fetch("/api/classes");
            const data = await res.json();
            const organikTags = (data.categories?.Organik || [])
                .map((c) => `<span class="taxonomy-tag">${escapeHtml(c.label_id)} (${escapeHtml(c.raw_label)})</span>`)
                .join("");
            const anorganikTags = (data.categories?.Anorganik || [])
                .map((c) => `<span class="taxonomy-tag">${escapeHtml(c.label_id)} · ${escapeHtml(c.sub_category)}</span>`)
                .join("");

            classesModalBody.innerHTML = `
                <div class="taxonomy-group">
                    <h4 style="color: #4ade80;">Organik (${data.organik_count})</h4>
                    <div class="taxonomy-tags">${organikTags}</div>
                </div>
                <div class="taxonomy-group">
                    <h4 style="color: #fb923c;">Anorganik (${data.anorganik_count})</h4>
                    <div class="taxonomy-tags">${anorganikTags}</div>
                </div>
            `;
        } catch (err) {
            classesModalBody.innerHTML = `<p>Gagal memuat taksonomi: ${escapeHtml(err.message)}</p>`;
        }
    });

    btnCloseModal.addEventListener("click", () => classesModal.classList.add("hidden"));
    classesModal.addEventListener("click", (e) => {
        if (e.target === classesModal) {
            classesModal.classList.add("hidden");
        }
    });

    window.addEventListener("resize", () => {
        resizeOverlayCanvas();
        if (state.lastDetections) {
            drawDetections(state.lastDetections);
        }
    });

    function checkCameraSecureContext() {
        if (!window.isSecureContext && !["localhost", "127.0.0.1"].includes(window.location.hostname)) {
            const portSuffix = window.location.port ? `:${window.location.port}` : "";
            const localhostUrl = `http://localhost${portSuffix}${window.location.pathname}`;
            if (placeholderTitle) {
                placeholderTitle.textContent = "Akses Kamera Membutuhkan localhost / HTTPS";
            }
            if (placeholderDesc) {
                placeholderDesc.innerHTML = `Browser memblokir kamera pada alamat HTTP non-localhost (<code>${escapeHtml(window.location.host)}</code>). Untuk memakai kamera di laptop ini, buka lewat <strong>localhost</strong> atau gunakan tab <strong>Upload Gambar</strong>.`;
            }
            if (btnOpenLocalhost) {
                btnOpenLocalhost.href = localhostUrl;
                btnOpenLocalhost.classList.remove("hidden");
            }
        }
    }

    // Inisialisasi awal
    syncThresholdUI(confSlider.value);
    renderStatsAndHistory();
    renderMitigationSpotlight();
    checkCameraSecureContext();
})();
