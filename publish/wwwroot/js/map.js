/**
 * Vietnam Landmarks Map - Interactive Leaflet Map Script
 */

let map;
let allLandmarks = [];
let markersMap = new Map(); // id -> L.marker
let markerClusterGroup; // Layer group for markers
let currentActiveCardId = null;

// Tọa độ trung tâm Việt Nam
const VIETNAM_CENTER = [16.0544, 107.5000];
const DEFAULT_ZOOM = 6;

document.addEventListener("DOMContentLoaded", () => {
    initMap();
    initEventListeners();
    fetchLandmarks();
});

/**
 * 1. Khởi tạo bản đồ Leaflet
 */
function initMap() {
    map = L.map("map", {
        center: VIETNAM_CENTER,
        zoom: DEFAULT_ZOOM,
        minZoom: 5,
        maxZoom: 18,
        zoomControl: false // Chúng ta sẽ tạo controls riêng hoặc đặt vị trí đẹp hơn
    });

    // Thêm nút zoom ở góc dưới bên phải
    L.control.zoom({ position: "bottomright" }).addTo(map);

    // Bản đồ OpenStreetMap nền
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors | Vietnam Tourism',
        maxZoom: 19
    }).addTo(map);

    markerClusterGroup = L.layerGroup().addTo(map);

    // Sự kiện click lên bản đồ -> Mở modal thêm danh lam với tọa độ tương ứng
    map.on("click", (e) => {
        const lat = e.latlng.lat.toFixed(6);
        const lng = e.latlng.lng.toFixed(6);

        document.getElementById("inputLat").value = lat;
        document.getElementById("inputLng").value = lng;

        const modalEl = document.getElementById("addLandmarkModal");
        const modal = new bootstrap.Modal(modalEl);
        modal.show();
    });
}

/**
 * 2. Tải danh sách danh lam từ REST API
 */
async function fetchLandmarks() {
    try {
        const response = await fetch("/api/landmarks");
        if (!response.ok) throw new Error("Không thể tải danh sách danh lam");
        
        allLandmarks = await response.json();
        renderLandmarks(allLandmarks);
    } catch (err) {
        console.error("Lỗi:", err);
        document.getElementById("landmarksList").innerHTML = `
            <div class="alert alert-danger p-3 fs-7">
                <i class="fa-solid fa-circle-exclamation me-1"></i> Không thể tải dữ liệu danh lam. Vui lòng kiểm tra kết nối!
            </div>
        `;
    }
}

/**
 * 3. Hiển thị Markers trên bản đồ & Danh sách thẻ bên Sidebar
 */
function renderLandmarks(landmarks) {
    // Xóa markers cũ
    markerClusterGroup.clearLayers();
    markersMap.clear();

    const listContainer = document.getElementById("landmarksList");
    listContainer.innerHTML = "";

    document.getElementById("visibleCount").textContent = landmarks.length;

    if (landmarks.length === 0) {
        listContainer.innerHTML = `
            <div class="text-center py-5 text-muted">
                <i class="fa-solid fa-map-location-dot fs-2 mb-2"></i>
                <p class="fs-7 mb-0">Không tìm thấy danh lam nào phù hợp.</p>
            </div>
        `;
        return;
    }

    landmarks.forEach((item) => {
        // Tạo Marker trên Leaflet
        const pinIcon = createCategoryIcon(item.Category);
        const marker = L.marker([item.Latitude, item.Longitude], { icon: pinIcon });

        // Popup HTML cho Marker
        const popupContent = `
            <div class="popup-card">
                <img src="${item.ImageUrl || 'https://images.unsplash.com/photo-1528127269322-539801943592?w=500'}" 
                     alt="${item.Name}" class="popup-img" onerror="this.src='https://images.unsplash.com/photo-1528127269322-539801943592?w=500'">
                <div class="popup-body">
                    <span class="badge ${getCategoryBadgeClass(item.Category)} mb-1">${item.Category}</span>
                    <h6 class="popup-title">${item.Name}</h6>
                    <p class="popup-addr"><i class="fa-solid fa-location-dot text-danger me-1"></i>${item.Address}</p>
                    <div class="d-flex justify-content-between align-items-center">
                        <span class="text-warning fw-bold fs-7"><i class="fa-solid fa-star"></i> ${item.Rating.toFixed(1)}</span>
                        <button class="btn btn-primary btn-sm fs-8 rounded-pill px-3" onclick="openDetailModal(${item.Id})">
                            Xem chi tiết
                        </button>
                    </div>
                </div>
            </div>
        `;

        marker.bindPopup(popupContent, { maxWidth: 300 });
        
        marker.on("click", () => {
            highlightSidebarCard(item.Id);
        });

        markerClusterGroup.addLayer(marker);
        markersMap.set(item.Id, marker);

        // Tạo thẻ bên Sidebar
        const card = createSidebarCard(item);
        listContainer.appendChild(card);
    });
}

/**
 * 4. Tạo biểu tượng icon màu sắc theo loại danh mục
 */
function createCategoryIcon(category) {
    let pinClass = "pin-nature";
    let iconClass = "fa-mountain-sun";

    switch (category) {
        case "Lịch sử - Văn hóa":
            pinClass = "pin-history";
            iconClass = "fa-landmark";
            break;
        case "Tâm linh":
            pinClass = "pin-spiritual";
            iconClass = "fa-place-of-worship";
            break;
        case "Du lịch & Nghỉ dưỡng":
            pinClass = "pin-resort";
            iconClass = "fa-umbrella-beach";
            break;
        default:
            pinClass = "pin-nature";
            iconClass = "fa-mountain-sun";
            break;
    }

    return L.divIcon({
        className: "custom-pin-container",
        html: `<div class="custom-pin ${pinClass}"><i class="fa-solid ${iconClass}"></i></div>`,
        iconSize: [34, 34],
        iconAnchor: [17, 34],
        popupAnchor: [0, -32]
    });
}

function getCategoryBadgeClass(category) {
    switch (category) {
        case "Lịch sử - Văn hóa": return "badge-history";
        case "Tâm linh": return "badge-spiritual";
        case "Du lịch & Nghỉ dưỡng": return "badge-resort";
        default: return "badge-nature";
    }
}

/**
 * 5. Tạo Card cho danh sách bên Sidebar
 */
function createSidebarCard(item) {
    const div = document.createElement("div");
    div.className = "landmark-card";
    div.id = `card-item-${item.Id}`;

    div.innerHTML = `
        <img src="${item.ImageUrl || 'https://images.unsplash.com/photo-1528127269322-539801943592?w=200'}" 
             alt="${item.Name}" class="landmark-card-img" onerror="this.src='https://images.unsplash.com/photo-1528127269322-539801943592?w=200'">
        <div class="landmark-card-body">
            <div>
                <div class="d-flex justify-content-between align-items-center mb-1">
                    <span class="badge ${getCategoryBadgeClass(item.Category)} badge-category">${item.Category}</span>
                    <span class="text-warning fs-8 fw-bold"><i class="fa-solid fa-star"></i> ${item.Rating.toFixed(1)}</span>
                </div>
                <h6 class="landmark-card-title" title="${item.Name}">${item.Name}</h6>
                <div class="landmark-card-address" title="${item.Address}">
                    <i class="fa-solid fa-location-dot text-danger me-1"></i>${item.Address}
                </div>
            </div>
            <div class="d-flex justify-content-between align-items-center mt-2 pt-1 border-top">
                <span class="fs-8 text-muted"><i class="fa-solid fa-tag me-1"></i>${item.TicketPrice || 'Miễn phí'}</span>
                <span class="badge bg-secondary-subtle text-secondary fs-8">${item.Region}</span>
            </div>
        </div>
    `;

    div.addEventListener("click", () => {
        focusOnLandmark(item);
    });

    return div;
}

/**
 * 6. Bay bản đồ mượt mà tới danh lam & mở popup
 */
function focusOnLandmark(item) {
    highlightSidebarCard(item.Id);

    map.flyTo([item.Latitude, item.Longitude], 13, {
        duration: 1.2
    });

    const marker = markersMap.get(item.Id);
    if (marker) {
        setTimeout(() => {
            marker.openPopup();
        }, 1200);
    }
}

function highlightSidebarCard(id) {
    if (currentActiveCardId) {
        const prev = document.getElementById(`card-item-${currentActiveCardId}`);
        if (prev) prev.classList.remove("active-card");
    }

    currentActiveCardId = id;
    const current = document.getElementById(`card-item-${id}`);
    if (current) {
        current.classList.add("active-card");
        current.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }
}

/**
 * 7. Lọc và Tìm kiếm theo Danh mục, Vùng miền, Từ khóa
 */
function applyFilters() {
    const searchVal = document.getElementById("searchInput").value.trim().toLowerCase();
    const regionVal = document.getElementById("regionFilter").value;
    const activeChip = document.querySelector("#categoryChips .chip.active");
    const categoryVal = activeChip ? activeChip.getAttribute("data-category") : "Tất cả";

    const filtered = allLandmarks.filter(item => {
        // Lọc danh mục
        const matchCategory = (categoryVal === "Tất cả" || item.Category === categoryVal);
        // Lọc vùng miền
        const matchRegion = (regionVal === "Tất cả" || item.Region === regionVal);
        // Lọc tìm kiếm
        const matchSearch = !searchVal || 
            item.Name.toLowerCase().includes(searchVal) || 
            item.Address.toLowerCase().includes(searchVal) || 
            item.Description.toLowerCase().includes(searchVal);

        return matchCategory && matchRegion && matchSearch;
    });

    renderLandmarks(filtered);
}

/**
 * 8. Khởi tạo các sự kiện giao diện
 */
function initEventListeners() {
    // Search input
    const searchInput = document.getElementById("searchInput");
    const clearBtn = document.getElementById("clearSearchBtn");

    searchInput.addEventListener("input", () => {
        if (searchInput.value.trim().length > 0) {
            clearBtn.classList.remove("d-none");
        } else {
            clearBtn.classList.add("d-none");
        }
        applyFilters();
    });

    clearBtn.addEventListener("click", () => {
        searchInput.value = "";
        clearBtn.classList.add("d-none");
        applyFilters();
    });

    // Region dropdown
    document.getElementById("regionFilter").addEventListener("change", applyFilters);

    // Category chips
    const chips = document.querySelectorAll("#categoryChips .chip");
    chips.forEach(chip => {
        chip.addEventListener("click", () => {
            chips.forEach(c => c.classList.remove("active"));
            chip.classList.add("active");
            applyFilters();
        });
    });

    // Reset Map button
    document.getElementById("resetMapBtn").addEventListener("click", () => {
        map.flyTo(VIETNAM_CENTER, DEFAULT_ZOOM);
    });

    // Toggle Sidebar button
    document.getElementById("btnToggleSidebar").addEventListener("click", () => {
        const sidebar = document.getElementById("sidebarPanel");
        sidebar.classList.toggle("collapsed");
        setTimeout(() => map.invalidateSize(), 300);
    });

    // My Location button
    document.getElementById("btnMyLocation").addEventListener("click", () => {
        if ("geolocation" in navigator) {
            navigator.geolocation.getCurrentPosition(
                pos => {
                    const lat = pos.coords.latitude;
                    const lng = pos.coords.longitude;
                    map.flyTo([lat, lng], 13);
                    L.circleMarker([lat, lng], {
                        radius: 8,
                        fillColor: "#2563eb",
                        color: "#ffffff",
                        weight: 3,
                        opacity: 1,
                        fillOpacity: 0.9
                    }).addTo(map).bindPopup("<b>Vị trí hiện tại của bạn</b>").openPopup();
                },
                err => {
                    alert("Không thể định vị vị trí: " + err.message);
                }
            );
        } else {
            alert("Trình duyệt không hỗ trợ Geolocation");
        }
    });

    // Form thêm danh lam mới submit
    const addForm = document.getElementById("addLandmarkForm");
    addForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        const submitBtn = document.getElementById("btnSubmitLandmark");
        submitBtn.disabled = true;
        submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span> Đang lưu...';

        const formData = new FormData(addForm);
        const data = {
            name: formData.get("Name"),
            category: formData.get("Category"),
            region: formData.get("Region"),
            address: formData.get("Address"),
            latitude: parseFloat(formData.get("Latitude")),
            longitude: parseFloat(formData.get("Longitude")),
            imageUrl: formData.get("ImageUrl") || null,
            ticketPrice: formData.get("TicketPrice") || "Miễn phí",
            bestTimeToVisit: formData.get("BestTimeToVisit") || "Quanh năm",
            description: formData.get("Description"),
            rating: 4.8
        };

        try {
            const resp = await fetch("/api/landmarks", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(data)
            });

            if (!resp.ok) {
                const errData = await resp.json();
                throw new Error(JSON.stringify(errData));
            }

            const created = await resp.json();
            allLandmarks.unshift(created); // Thêm lên đầu danh sách

            // Đóng Modal & Reset form
            bootstrap.Modal.getInstance(document.getElementById("addLandmarkModal")).hide();
            addForm.reset();

            // Cập nhật lại giao diện
            applyFilters();
            focusOnLandmark(created);

            alert(`Thành công! Danh lam "${created.name}" đã được lưu vào Database và ghim lên bản đồ.`);
        } catch (err) {
            console.error("Lỗi khi thêm danh lam:", err);
            alert("Lỗi khi thêm: " + err.message);
        } finally {
            submitBtn.disabled = false;
            submitBtn.innerHTML = '<i class="fa-solid fa-floppy-disk me-1"></i> Lưu Vào Cơ Sở Dữ Liệu';
        }
    });
}

/**
 * 9. Mở Modal hiển thị chi tiết thông tin danh lam
 */
window.openDetailModal = function(id) {
    const item = allLandmarks.find(l => l.Id === id || l.id === id);
    if (!item) return;

    document.getElementById("detailName").textContent = item.Name || item.name;
    document.getElementById("detailAddress").textContent = item.Address || item.address;
    document.getElementById("detailRegion").textContent = item.Region || item.region;
    document.getElementById("detailRating").textContent = (item.Rating || item.rating || 4.8).toFixed(1);
    document.getElementById("detailPrice").textContent = item.TicketPrice || item.ticketPrice || "Miễn phí";
    document.getElementById("detailBestTime").textContent = item.BestTimeToVisit || item.bestTimeToVisit || "Quanh năm";
    document.getElementById("detailDesc").textContent = item.Description || item.description;

    const imgEl = document.getElementById("detailImage");
    const imgUrl = item.ImageUrl || item.imageUrl || "https://images.unsplash.com/photo-1528127269322-539801943592?w=1000";
    imgEl.style.backgroundImage = `url('${imgUrl}')`;

    const cat = item.Category || item.category;
    document.getElementById("detailCategoryBadge").innerHTML = `
        <span class="badge ${getCategoryBadgeClass(cat)} fs-7 px-3 py-2 rounded-pill shadow-sm">${cat}</span>
    `;

    // Google Maps link
    const lat = item.Latitude || item.latitude;
    const lng = item.Longitude || item.longitude;
    document.getElementById("detailDirectionsBtn").href = `https://www.google.com/maps/dir/?api=1&destination=${lat},${lng}`;

    const modal = new bootstrap.Modal(document.getElementById("landmarkDetailModal"));
    modal.show();
};
