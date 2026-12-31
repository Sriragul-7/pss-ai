const $ = (id) => document.getElementById(id);
const words = {
	"Build your order in lots. See volume rates and delivery dates as you go.":
		"தொகுப்புகளாகத் தேர்ந்தெடுத்து விலை மற்றும் விநியோகத் தேதியைப் பாருங்கள்.",
	"Order Sheet": "ஆர்டர் பட்டியல்",
	Gallery: "படங்கள்",
	Design: "வடிவம்",
	Designs: "வடிவங்கள்",
	"Reorder my last order": "கடைசி ஆர்டரை மீண்டும் நிரப்பு",
	"Your usual designs": "வழக்கமான வடிவங்கள்",
	"Price per piece": "ஒரு சேலை விலை",
	Availability: "கிடைக்கும் நிலை",
	Lots: "தொகுப்புகள்",
	"Line total": "மொத்த விலை",
	Bookable: "பதிவு செய்யலாம்",
	pcs: "சேலைகள்",
	"Place Order Request": "ஆர்டர் கோருக",
	"Order details": "ஆர்டர் விவரம்",
	"Delivery notes": "விநியோகக் குறிப்புகள்",
	"PO / reference number": "கொள்முதல் / குறிப்பு எண்",
	"Preferred delivery date": "விருப்பமான விநியோக தேதி",
	"Credit limit": "கடன் வரம்பு",
	Outstanding: "நிலுவை",
	"Credit available": "கிடைக்கும் கடன்",
	"Last order": "கடைசி ஆர்டர்",
	"Open requests": "நிலுவை கோரிக்கைகள்",
	"No limit": "வரம்பில்லை",
	"Minimum order": "குறைந்தபட்சம்",
	Pieces: "சேலைகள்",
	"you have": "தேர்வு",
	Maximum: "அதிகபட்சம்",
	"Use lots of": "தொகுப்பு அளவு",
	"Above available credit. You may still request manager approval.":
		"கடன் வரம்பை மீறுகிறது. மேலாளர் ஒப்புதலைக் கோரலாம்.",
	Estimated: "தோராயமாக",
	"No submitted orders yet": "இன்னும் உறுதியான ஆர்டர்கள் இல்லை",
	"Check the highlighted quantities.": "குறிப்பிட்ட எண்ணிக்கைகளைச் சரிபார்க்கவும்.",
	"Saved quantities need review.": "எண்ணிக்கைகளைச் சரிபார்க்கவும்.",

	"Silks & Sarees": "பட்டு மற்றும் சேலைகள்",
	"Wholesale collection": "மொத்த விற்பனை",
	"Saree Studio": "சேலை அரங்கம்",
	"Choose a design and quantity to see when your sarees will be ready.":
		"வடிவத்தையும் எண்ணிக்கையையும் தேர்ந்தெடுத்து சேலைகள் தயாராகும் தேதியை அறியுங்கள்.",
	"Explore designs": "வடிவங்கள்",
	"The collection": "சேலைத் தொகுப்பு",
	"Available now": "இருப்பில் உள்ளது",
	"In production": "நெசவில் உள்ளது",
	"Made to order": "ஆர்டரின் பேரில்",
	"Search designs": "வடிவங்களைத் தேடுங்கள்",
	"Illustrations are shown where product photos are unavailable.":
		"புகைப்படம் இல்லாத இடங்களில் மாதிரி ஓவியங்கள் காட்டப்படுகின்றன.",
	All: "அனைத்தும்",
	Sarees: "சேலைகள்",
	"Ready by": "தயாராகும் நாள்",
	"Rate on request": "விலை கேட்கவும்",
	Remove: "நீக்கு",
	Quantity: "எண்ணிக்கை",
	Close: "மூடு",
	"No designs match your filters.": "பொருந்தும் சேலைகள் இல்லை.",
	Total: "மொத்தம்",
	"Request Order": "ஆர்டர் கோருக",
	"Request received": "கோரிக்கை பெறப்பட்டது",
	Order: "ஆர்டர்",
	"Our manager will confirm your order.": "மேலாளர் உங்கள் ஆர்டரை உறுதி செய்வார்.",
	Preview: "முன்னோட்டம்",
	Decrease: "குறைக்க",
	Increase: "அதிகரிக்க",
	"Delivery by": "வழங்கும் தேதி",
	"Checking…": "சரிபார்க்கிறோம்…",
	"Check your connection and try again.": "இணைப்பைச் சரிபார்த்து மீண்டும் முயலவும்.",
	"Please ask Pattudai to link your login to one customer.":
		"உங்கள் கணக்கை வாடிக்கையாளருடன் இணைக்க பட்டுடையை அணுகவும்.",
	"Offline · Showing the last loaded catalogue.":
		"இணைப்பு இல்லை · கடைசியாகப் பதிவிறக்கிய சேலைகள்.",
	"Black Underpick Cotton Saree": "கருப்பு அண்டர்பிக் பருத்திச் சேலை",
	"Almond Underpick Cotton Saree": "பாதாம் அண்டர்பிக் பருத்திச் சேலை",
	"Blue Dobby Silk Saree": "நீல டாபி பட்டுச் சேலை",
	"Green Dobby Silk Saree": "பச்சை டாபி பட்டுச் சேலை",
	"Red Dropbox Silk Saree": "சிவப்பு டிராப் பாக்ஸ் பட்டுச் சேலை",
	"Maroon Dropbox Silk Saree": "அரக்கு டிராப் பாக்ஸ் பட்டுச் சேலை",
};
let tamil = false;
try {
	tamil = localStorage.getItem("studio-lang") === "ta";
} catch {}
const t = (key) => (tamil ? words[key] || key : key);
const escapeText = (text) =>
	String(text)
		.replaceAll("&", "&amp;")
		.replaceAll("<", "&lt;")
		.replaceAll(">", "&gt;")
		.replaceAll('"', "&quot;");
const dateLabel = (date) =>
	new Date(date + "T12:00:00").toLocaleDateString(tamil ? "ta-IN" : "en-GB", {
		day: "numeric",
		month: "short",
		year: "numeric",
	});
const money = (item, n = 1) =>
	item.rate == null
		? t("Rate on request")
		: new Intl.NumberFormat(tamil ? "ta-IN" : "en-IN", {
				style: "currency",
				currency: item.currency,
				maximumFractionDigits: 2,
				minimumFractionDigits: 0,
		  }).format(item.rate * n);
let items = [],
	group = "",
	featured,
	sending = false,
	issue = "";
const retry = "Check your connection and try again.";
async function api(method, args = {}) {
	const response = await fetch("/api/method/pattudai.pattudai_ai.portal.api." + method, {
		method: "POST",
		headers: {
			"Content-Type": "application/json",
			"X-Frappe-CSRF-Token": document.querySelector('meta[name="csrf-token"]').content,
		},
		body: JSON.stringify(args),
	});
	if (!response.ok) {
		const body = await response.json().catch(() => ({}));
		if (response.status === 417 && body._server_messages) {
			const messages = JSON.parse(body._server_messages);
			throw new Error(JSON.parse(messages.at(-1)).message);
		}
		throw new Error(
			response.status === 403
				? "Please ask Pattudai to link your login to one customer."
				: retry
		);
	}
	return (await response.json()).message;
}

// Draw a labelled textile illustration only for designs without a site photo.
function textile(item) {
	const canvas = document.createElement("canvas");
	canvas.width = 1200;
	canvas.height = 760;
	const ctx = canvas.getContext("2d");
	const colours = {
		MR: "#79132f",
		RD: "#b21b27",
		BL: "#123e74",
		GR: "#095244",
		AN: "#d4ae7b",
		BK: "#25222c",
	};
	const color = colours[item.item_code.split("-").pop()] || "#7a1f2b";
	ctx.fillStyle = color;
	ctx.fillRect(0, 0, 1200, 760);
	ctx.translate(600, 380);
	ctx.rotate(item.item_code.endsWith("BL") ? 0.26 : -0.29);
	const gold = ctx.createLinearGradient(-700, 0, 700, 0);
	["#a36c2d", "#fbe3a0", "#bc8635", "#ffe8a2", "#bc8336"].forEach((c, i) =>
		gold.addColorStop(i / 4, c)
	);
	function flower(x, y, size) {
		ctx.save();
		ctx.translate(x, y);
		ctx.scale(size, size);
		ctx.fillStyle = gold;
		for (let i = 0; i < 8; i++) {
			ctx.rotate(Math.PI / 4);
			ctx.beginPath();
			ctx.ellipse(0, 11, 3.5, 7, 0, 0, Math.PI * 2);
			ctx.fill();
		}
		ctx.beginPath();
		ctx.arc(0, 0, 3, 0, Math.PI * 2);
		ctx.fill();
		ctx.restore();
	}
	for (let j = -7; j < 7; j++)
		for (let i = -8; i < 9; i++) flower(i * 117 + (j % 2) * 58, j * 92, 0.81);
	ctx.fillStyle = gold;
	for (const y of [92, 100, 107, 123, 139, 226, 239, 253, 262, 269, 283, 289])
		ctx.fillRect(-900, y, 1800, y === 139 ? 82 : 4);
	ctx.strokeStyle = color;
	ctx.lineWidth = 2;
	for (let i = -12; i <= 12; i++) {
		ctx.save();
		ctx.translate(i * 82, 180);
		ctx.rotate(Math.PI / 4);
		ctx.strokeRect(-28, -28, 56, 56);
		ctx.fillStyle = color;
		ctx.fillRect(-23, -23, 46, 46);
		ctx.restore();
		flower(i * 82, 180, 1.1);
		for (let k = 0; k < 5; k++) {
			ctx.fillStyle = gold;
			ctx.fillRect(i * 82 + k * 16, 112, 7, 8);
			ctx.fillRect(i * 82 + k * 16, 245, 7, 5);
		}
	}
	ctx.resetTransform();
	for (let i = 0; i < 760; i += 3) {
		ctx.fillStyle = "#ffffff12";
		ctx.fillRect(0, i, 1200, 1);
	}
	ctx.translate(600, 380);
	ctx.rotate(0.53);
	for (let i = -820; i < 820; i++) {
		const phase = i * 0.023 + Math.sin(i * 0.009) * 1.6;
		const light = Math.sin(phase) + 0.44 * Math.sin(phase * 2 + 0.7);
		ctx.fillStyle =
			light > 0
				? "rgba(255,227,194," + light * 0.19 + ")"
				: "rgba(12,0,12," + -light * 0.44 + ")";
		ctx.fillRect(i, -900, 1.5, 1800);
	}
	return canvas.toDataURL("image/jpeg", 0.93);
}

let dispose = () => {},
	generation = 0;
const motion = matchMedia("(prefers-reduced-motion: reduce)");
async function feature(item) {
	featured = item;
	const current = ++generation;
	dispose();
	$("preview").src = item.src;
	$("preview").alt = $("caption").textContent = t(item.item_name);
	if (motion.matches || !window.WebGL2RenderingContext) return;
	const canvas = document.createElement("canvas");
	const context = canvas.getContext("webgl2", { alpha: true, antialias: true });
	if (!context) return;
	try {
		const THREE = await import("three");
		const source = new Image();
		source.src = item.src;
		await source.decode();
		if (current !== generation) return;
		const renderer = new THREE.WebGLRenderer({
			canvas,
			context,
			alpha: true,
			antialias: true,
		});
		renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
		const scene = new THREE.Scene(),
			camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 10);
		camera.position.z = 4;
		const texture = new THREE.Texture(source);
		texture.colorSpace = THREE.SRGBColorSpace;
		texture.needsUpdate = true;
		const plane = new THREE.PlaneGeometry(2.22, 2.22, 100, 64);
		const material = new THREE.MeshStandardMaterial({ map: texture, roughness: 0.68 });
		const mesh = new THREE.Mesh(plane, material);
		const light = new THREE.DirectionalLight(0xffefd3, 2.1);
		light.position.set(-1, 2, 3);
		scene.add(mesh, light, new THREE.AmbientLight(0xffffff, 1.65));
		const host = $("silk");
		host.append(canvas);
		const resize = new ResizeObserver(() => {
			renderer.setSize(host.clientWidth, host.clientHeight, false);
			const ratio =
				host.clientWidth /
				host.clientHeight /
				(source.naturalWidth / source.naturalHeight);
			texture.repeat.set(Math.min(1, ratio), Math.min(1, 1 / ratio));
			texture.offset.set((1 - texture.repeat.x) / 2, (1 - texture.repeat.y) / 2);
		});
		resize.observe(host);
		let frame,
			aim = 0;
		host.onpointermove = (e) =>
			(aim = (e.clientX - host.getBoundingClientRect().left) / host.clientWidth - 0.5);
		host.onpointerleave = () => (aim = 0);
		const pos = plane.attributes.position;
		function draw(ms) {
			mesh.rotation.y += (aim * 0.2 - mesh.rotation.y) * 0.04;
			for (let i = 0; i < pos.count; i++) {
				const x = pos.getX(i),
					y = pos.getY(i);
				pos.setZ(
					i,
					0.064 * Math.sin(6 * x - 3 * y + ms * 0.0008) +
						0.025 * Math.sin(x * 13 + y * 4 - ms * 0.001)
				);
			}
			pos.needsUpdate = true;
			plane.computeVertexNormals();
			renderer.render(scene, camera);
			frame = requestAnimationFrame(draw);
		}
		function resume() {
			cancelAnimationFrame(frame);
			if (!document.hidden) frame = requestAnimationFrame(draw);
		}
		document.addEventListener("visibilitychange", resume);
		resume();
		dispose = () => {
			cancelAnimationFrame(frame);
			resize.disconnect();
			document.removeEventListener("visibilitychange", resume);
			host.onpointermove = host.onpointerleave = null;
			plane.dispose();
			material.dispose();
			texture.dispose();
			renderer.dispose();
			renderer.forceContextLoss();
			canvas.remove();
			dispose = () => {};
		};
	} catch {
		canvas.remove();
	}
}
motion.onchange = () => featured && feature(featured);
window.addEventListener("pagehide", () => dispose());

function labels() {
	document.documentElement.lang = tamil ? "ta" : "en";
	document.title = t("Saree Studio") + " · Pattudai";
	document.querySelectorAll("[data-t]").forEach((el) => (el.textContent = t(el.dataset.t)));
	$("lang").textContent = tamil ? "English" : "தமிழ்";
	$("search").placeholder = t("Search designs");
	$("search").setAttribute("aria-label", t("Search designs"));
	$("close").setAttribute("aria-label", t("Close"));
	if (featured) $("preview").alt = $("caption").textContent = t(featured.item_name);
	$("notice").textContent = t(
		issue || (!navigator.onLine ? "Offline · Showing the last loaded catalogue." : "")
	);
}
let summary,
	gallery = false,
	promised = "",
	warning = "";
const format = (rate, currency = summary.currency) => money({ rate, currency });
const selected = () => items.filter((i) => i.qty > 0);
const price = (item) =>
	item.slabs.filter((s) => s.qty <= Math.max(item.lot, item.qty)).at(-1)?.rate;
const estimate = (item) =>
	item.previews.find((r) => r.through >= Math.max(item.qty, item.lot))?.estimate || item;
function metrics(target, values) {
	$(target).replaceChildren();
	for (const [label, value] of values) {
		const block = document.createElement("div"),
			caption = document.createElement("span"),
			amount = document.createElement("strong");
		caption.textContent = t(label);
		amount.textContent = value;
		block.append(caption, amount);
		$(target).append(block);
	}
}
function accountStrip() {
	$("buyer").textContent = summary.customer;
	metrics("account", [
		["Credit limit", summary.limit ? format(summary.limit) : t("No limit")],
		["Outstanding", format(summary.outstanding)],
		[
			"Credit available",
			summary.available == null ? t("No limit") : format(summary.available),
		],
		["Last order", summary.last_date ? dateLabel(summary.last_date) : "—"],
		["Open requests", summary.requests],
	]);
	$("reorder").disabled = !items.some((i) => summary.previous[i.item_code]);
	$("reorder").title = summary.last_date ? "" : t("No submitted orders yet");
	$("usual").replaceChildren();
	for (const code of summary.usual) {
		const item = items.find((i) => i.item_code === code);
		if (!item) continue;
		if (!$("usual").children.length) $("usual").textContent = t("Your usual designs");
		const button = document.createElement("button");
		button.textContent = t(item.item_name);
		button.onclick = () => {
			resetFilters();
			catalogue();
			$(code).querySelector("input").focus();
		};
		$("usual").append(button);
	}
}
function check(item) {
	if (!Number.isInteger(item.qty) || item.qty < 0 || item.qty % item.lot)
		return t("Use lots of") + " " + item.lot;
	if (item.qty > item.maximum)
		return (
			t("Maximum") + ": " + Math.floor(item.maximum / item.lot) * item.lot + " " + t("pcs")
		);
	return "";
}
function updateRow(item) {
	const row = $(item.item_code);
	if (!row) return;
	const problem = check(item);
	const rate = item.live?.rate ?? price(item);
	const info = item.live || estimate(item);
	const badge = row.querySelector(".badge");
	badge.textContent = t(info.status);
	badge.className =
		"badge " + ({ "Available now": "green", "In production": "amber" }[info.status] || "");
	row.querySelector(".ready").textContent =
		(info.reason_en.startsWith("Weekly") ? t("Estimated") : t("Ready by")) +
		" " +
		dateLabel(info.promise_date);
	row.querySelector(".ready").title = info[tamil ? "reason_ta" : "reason_en"];
	row.querySelector(".book").textContent =
		t("Bookable") + ": " + Math.max(0, item.atp) + " " + t("pcs");
	row.querySelector(".amount").textContent =
		problem || !item.qty ? "—" : format(rate == null ? null : rate * item.qty, item.currency);
	row.querySelector(".problem").textContent = problem;
	row.querySelector("input").setAttribute("aria-invalid", !!problem);
	row.querySelector(".minus").disabled = !item.qty;
	row.querySelector(".plus").disabled = item.qty + item.lot > item.maximum;
	row.querySelectorAll(".tier").forEach((el, index) =>
		el.classList.toggle("current", item.slabs[index].rate === rate)
	);
	row.classList.toggle("chosen", item.qty > 0);
}
function change(item, qty) {
	item.qty = qty;
	item.live = null;
	clearTimeout(item.timer);
	const version = ++item.version;
	item.pending = qty > 0 && !check(item) && navigator.onLine;
	updateRow(item);
	totals();
	if (!item.pending) return;
	item.timer = setTimeout(async () => {
		try {
			const data = await api("get_availability", { item_code: item.item_code, qty });
			if (version !== item.version) return;
			item.live = data;
			item.atp = data.atp;
			item.maximum = data.maximum;
		} catch {
			if (version === item.version) $("notice").textContent = t(retry);
		} finally {
			if (version === item.version) {
				item.pending = false;
				updateRow(item);
				totals();
			}
		}
	}, 300);
}
function totals() {
	const lines = selected();
	let pieces = 0,
		total = 0,
		unknown = false,
		next = null;
	promised = "";
	for (const item of lines) {
		pieces += item.qty;
		const rate = item.live?.rate ?? price(item);
		if (rate == null) unknown = true;
		total += item.qty * rate;
		const date = (item.live || estimate(item)).promise_date;
		if (date > promised) promised = date;
		const slab = item.slabs.find((s) => s.qty > item.qty && s.rate < rate);
		if (slab && (!next || slab.qty - item.qty < next.more)) {
			next = {
				more: slab.qty - item.qty,
				saving: format(rate - slab.rate, item.currency),
				code: item.item_code,
			};
		}
	}
	const invalid = items.some((i) => check(i));
	const minimum = summary.minimum;
	$("progress").max = minimum;
	$("progress").value = pieces;
	$("minimum").textContent =
		t("Minimum order") + ": " + minimum + " " + t("pcs") + ", " + t("you have") + " " + pieces;
	metrics("metrics", [
		["Pieces", pieces],
		["Designs", lines.length],
		["Total", format(unknown ? null : total, items[0]?.currency)],
		["Delivery by", promised ? dateLabel(promised) : "—"],
	]);
	$("place").disabled = pieces < minimum || invalid || lines.some((i) => i.pending) || sending;
	warning =
		summary.available != null && total > summary.available
			? t("Above available credit. You may still request manager approval.")
			: "";
	let tip = "";
	if (next)
		tip = tamil
			? `${next.code} · மேலும் ${next.more} சேலைகளுக்கு ஒரு சேலைக்கு ${next.saving} குறையும்`
			: `${next.code} · Add ${next.more} more pieces to save ${next.saving} per saree`;
	$("advice").textContent = invalid
		? t("Check the highlighted quantities.")
		: [warning, tip].filter(Boolean).join(" · ");
	$("advice").classList.toggle("warn", !!warning || invalid);
	$("review").textContent = [
		pieces + " " + t("pcs"),
		format(unknown ? null : total, items[0]?.currency),
		warning,
	]
		.filter(Boolean)
		.join(" · ");
}
function catalogue() {
	if (!summary) return;
	const chips = $("groups");
	chips.replaceChildren();
	for (const key of ["", ...new Set(items.map((i) => i.item_group))]) {
		const chip = document.createElement("button");
		chip.textContent = t(key || "All");
		chip.setAttribute("aria-pressed", group === key);
		chip.onclick = () => {
			group = key;
			catalogue();
			chips.querySelector("[aria-pressed=true]").focus();
		};
		chips.append(chip);
	}
	$("grid").classList.toggle("gallery", gallery);
	$("gallery").setAttribute("aria-pressed", gallery);
	$("sheet").setAttribute("aria-pressed", !gallery);
	const rows = $("rows");
	rows.replaceChildren();
	const term = $("search").value.toLowerCase().trim();
	for (const item of items) {
		if (group && group !== item.item_group) continue;
		if ($("available").checked && item.status !== "Available now") continue;
		if (
			![item.item_code, item.item_name, t(item.item_name)]
				.join(" ")
				.toLowerCase()
				.includes(term)
		)
			continue;
		const row = document.createElement("tr");
		row.id = item.item_code;
		const name = escapeText(t(item.item_name));
		row.innerHTML = `<td class="design"><button class="thumb" aria-label="${t(
			"Preview"
		)} ${name}"><img alt="${name}"></button><div><strong>${name}</strong><span>${escapeText(
			t(item.item_group)
		)} · ${escapeText(item.item_code)}</span></div></td>
   <td class="rates"><div>${item.slabs
		.map((s) => `<span class="tier">${s.qty}+ <b>${format(s.rate, item.currency)}</b></span>`)
		.join("")}</div></td>
   <td class="status"><span class="badge"></span><span class="book"></span><span class="ready"></span></td>
   <td class="units"><div class="step"><button class="minus" aria-label="${t("Decrease")} ${
			item.lot
		}">−</button>
   <input type="number" inputmode="numeric" min="0" step="${item.lot}" value="${
			item.qty
		}" aria-label="${t("Quantity")} ${name}">
   <button class="plus" aria-label="${t("Increase")} ${item.lot}">+</button></div>
   <span>${t("Lots")} × ${item.lot} ${t("pcs")}</span><div class="problem"></div></td>
   <td class="amount"></td>`;
		row.querySelector("img").src = item.src;
		row.querySelector(".thumb").onclick = () => {
			feature(item);
			$("silk").scrollIntoView({ block: "center" });
		};
		const input = row.querySelector("input");
		input.oninput = () => change(item, Number(input.value));
		input.onfocus = () => input.select();
		input.onblur = () => (input.value = item.qty);
		for (const direction of [-1, 1]) {
			row.querySelector(direction < 0 ? ".minus" : ".plus").onclick = () => {
				const value =
					direction < 0
						? Math.ceil(item.qty / item.lot) - 1
						: Math.floor(item.qty / item.lot) + 1;
				input.value = Math.max(0, value * item.lot);
				change(item, Number(input.value));
			};
		}
		rows.append(row);
		updateRow(item);
	}
	if (!rows.children.length)
		rows.innerHTML =
			'<tr><td colspan="5">' + t("No designs match your filters.") + "</td></tr>";
	totals();
}
function resetFilters() {
	group = "";
	$("search").value = "";
	$("available").checked = false;
}
$("reorder").onclick = () => {
	resetFilters();
	for (const item of items) change(item, summary.previous[item.item_code] || 0);
	catalogue();
};
$("place").onclick = () => {
	$("title").dataset.t = "Order details";
	$("title").textContent = t("Order details");
	$("request").hidden = false;
	$("success").textContent = $("error").textContent = "";
	$("preferred").min = $("preferred").value = promised;
	$("details").showModal();
	$("po").focus();
};
$("request").onsubmit = async (event) => {
	event.preventDefault();
	if (sending) return;
	sending = true;
	$("submit").disabled = $("close").disabled = true;
	try {
		const lines = selected().map(({ item_code, qty }) => ({ item_code, qty }));
		const result = await api("request_order", {
			cart_json: JSON.stringify(lines),
			po_no: $("po").value,
			preferred_date: $("preferred").value,
			delivery_notes: $("notes").value,
		});
		$("request").hidden = true;
		$("request").reset();
		$("title").dataset.t = "Request received";
		$("title").textContent = t("Request received");
		$("success").textContent = [
			result.order_name,
			t("Ready by") + " " + dateLabel(result.promise_date),
			t("Our manager will confirm your order."),
		].join(" · ");
		resetFilters();
		items.forEach((i) => {
			i.qty = 0;
			i.live = null;
		});
		catalogue();
		await load();
	} catch (e) {
		$("error").textContent = t(e.message || retry);
	} finally {
		sending = false;
		$("submit").disabled = $("close").disabled = false;
		totals();
	}
};
$("details").oncancel = (e) => {
	if (sending) e.preventDefault();
};
$("close").onclick = () => $("details").close();
$("sheet").onclick = () => {
	gallery = false;
	catalogue();
};
$("gallery").onclick = () => {
	gallery = true;
	catalogue();
};
$("search").oninput = $("available").onchange = () => {
	if (summary) catalogue();
};
$("lang").onclick = () => {
	tamil = !tamil;
	try {
		localStorage.setItem("studio-lang", tamil ? "ta" : "en");
	} catch {}
	labels();
	if (summary) {
		accountStrip();
		catalogue();
	}
};
window.addEventListener("offline", labels);
window.addEventListener("online", () => {
	if (issue) location.reload();
	else labels();
});
new ResizeObserver(
	() => (document.body.style.paddingBottom = $("bar").offsetHeight + 20 + "px")
).observe($("bar"));
async function load() {
	labels();
	try {
		[items, summary] = await Promise.all([
			api("get_catalogue", { offline_preview: 1 }),
			api("buyer_summary"),
		]);
		items.sort((a, b) => a.status.localeCompare(b.status));
		for (const item of items) {
			item.qty = 0;
			item.version = 0;
			item.src = item.image || textile(item);
		}
		if (items.length) feature(items.find((i) => i.item_code.endsWith("-MR")) || items[0]);
		accountStrip();
		catalogue();
	} catch (e) {
		issue = e.message.includes("link your login") ? e.message : retry;
		labels();
		$("rows").replaceChildren();
	}
}
load();
