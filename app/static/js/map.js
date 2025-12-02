// ==================== MAP.JS ====================

let map = null;
let markers = [];
let userMarker = null;

// ==================== INIT MAP ====================
function initMap(containerId, options = {}) {
    const defaults = {
        center: [55.7558, 37.6173], // Москва
        zoom: 11,
        scrollWheelZoom: true
    };

    const config = { ...defaults, ...options };

    map = L.map(containerId).setView(config.center, config.zoom);

    // Тёмная тема для карты
    L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
        subdomains: 'abcd',
        maxZoom: 19
    }).addTo(map);

    // Пытаемся получить геолокацию
    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(
            (position) => {
                const { latitude, longitude } = position.coords;
                map.setView([latitude, longitude], 13);

                // Маркер пользователя
                userMarker = L.marker([latitude, longitude], {
                    icon: createUserIcon()
                }).addTo(map);
                userMarker.bindPopup('Вы здесь').openPopup();
            },
            (error) => {
                console.log('Geolocation error:', error);
            }
        );
    }

    return map;
}

// ==================== CUSTOM ICONS ====================
function createEventIcon(category) {
    const colors = {
        'Путешествия': '#6366f1',
        'Спорт': '#22c55e',
        'Музыка': '#ec4899',
        'Настольные игры': '#f59e0b',
        'Кино': '#ef4444',
        'Еда': '#14b8a6',
        'Искусство': '#8b5cf6',
        'Технологии': '#3b82f6'
    };

    const color = colors[category] || '#6366f1';

    return L.divIcon({
        className: 'custom-marker',
        html: `
            <div class="marker-pin" style="background: ${color}">
                <span class="marker-icon">${getCategoryIcon(category)}</span>
            </div>
            <div class="marker-pulse" style="background: ${color}"></div>
        `,
        iconSize: [40, 50],
        iconAnchor: [20, 50],
        popupAnchor: [0, -50]
    });
}

function createUserIcon() {
    return L.divIcon({
        className: 'user-marker',
        html: `
            <div class="user-marker-dot"></div>
            <div class="user-marker-pulse"></div>
        `,
        iconSize: [20, 20],
        iconAnchor: [10, 10]
    });
}

function getCategoryIcon(category) {
    const icons = {
        'Путешествия': '✈️',
        'Спорт': '⚽',
        'Музыка': '🎵',
        'Настольные игры': '🎲',
        'Кино': '🎬',
        'Еда': '🍕',
        'Искусство': '🎨',
        'Технологии': '💻'
    };
    return icons[category] || '📍';
}

// ==================== MARKERS ====================
function addEventMarkers(events) {
    clearMarkers();

    events.forEach(event => {
        if (event.latitude && event.longitude) {
            const marker = L.marker([event.latitude, event.longitude], {
                icon: createEventIcon(event.category?.name)
            }).addTo(map);

            const popupContent = createEventPopup(event);
            marker.bindPopup(popupContent);

            markers.push(marker);
        }
    });

    // Подгоняем карту под все маркеры
    if (markers.length > 0) {
        const group = L.featureGroup(markers);
        map.fitBounds(group.getBounds().pad(0.1));
    }
}

function createEventPopup(event) {
    const date = new Date(event.date_start);
    const formattedDate = date.toLocaleDateString('ru-RU', {
        day: 'numeric',
        month: 'short',
        hour: '2-digit',
        minute: '2-digit'
    });

    return `
        <div class="map-popup">
            <h3 class="popup-title">${event.title}</h3>
            <div class="popup-meta">
                <span>📅 ${formattedDate}</span>
                <span>👥 ${event.participants_count}/${event.max_participants}</span>
            </div>
            <p class="popup-location">📍 ${event.location_name || event.address}</p>
            <a href="/events/${event.id}" class="popup-link">Подробнее →</a>
        </div>
    `;
}

function clearMarkers() {
    markers.forEach(marker => marker.remove());
    markers = [];
}

// ==================== LOCATION PICKER ====================
function initLocationPicker(containerId, latInput, lngInput, addressInput) {
    const pickerMap = initMap(containerId, { zoom: 10 });
    let pickerMarker = null;

    pickerMap.on('click', function(e) {
        const { lat, lng } = e.latlng;

        // Обновляем маркер
        if (pickerMarker) {
            pickerMarker.setLatLng([lat, lng]);
        } else {
            pickerMarker = L.marker([lat, lng]).addTo(pickerMap);
        }

        // Заполняем поля
        document.getElementById(latInput).value = lat.toFixed(6);
        document.getElementById(lngInput).value = lng.toFixed(6);

        // Обратное геокодирование
        reverseGeocode(lat, lng).then(address => {
            if (address) {
                document.getElementById(addressInput).value = address;
            }
        });
    });

    return pickerMap;
}

async function reverseGeocode(lat, lng) {
    try {
        const response = await fetch(
            `https://nominatim.openstreetmap.org/reverse?format=json&lat=${lat}&lon=${lng}`
        );
        const data = await response.json();
        return data.display_name;
    } catch (error) {
        console.error('Geocoding error:', error);
        return null;
    }
}

// ==================== SEARCH LOCATION ====================
async function searchLocation(query) {
    try {
        const response = await fetch(
            `https://nominatim.openstreetmap.org/search?format=json&q=${encodeURIComponent(query)}`
        );
        const results = await response.json();
        return results.map(r => ({
            name: r.display_name,
            lat: parseFloat(r.lat),
            lng: parseFloat(r.lon)
        }));
    } catch (error) {
        console.error('Search error:', error);
        return [];
    }
}

// ==================== CSS FOR MARKERS ====================
const markerStyles = document.createElement('style');
markerStyles.textContent = `
    .custom-marker {
        background: none;
        border: none;
    }

    .marker-pin {
        width: 40px;
        height: 40px;
        border-radius: 50% 50% 50% 0;
        transform: rotate(-45deg);
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
    }

    .marker-icon {
        transform: rotate(45deg);
        font-size: 18px;
    }

    .marker-pulse {
        width: 20px;
        height: 20px;
        border-radius: 50%;
        opacity: 0.4;
        position: absolute;
        bottom: -5px;
        left: 10px;
        animation: pulse 2s infinite;
    }

    .user-marker {
        background: none;
        border: none;
    }

    .user-marker-dot {
        width: 16px;
        height: 16px;
        background: #3b82f6;
        border: 3px solid white;
        border-radius: 50%;
        box-shadow: 0 2px 8px rgba(0,0,0,0.3);
    }

    .user-marker-pulse {
        position: absolute;
        width: 40px;
        height: 40px;
        background: rgba(59, 130, 246, 0.3);
        border-radius: 50%;
        top: -12px;
        left: -12px;
        animation: pulse 2s infinite;
    }

    .map-popup {
        min-width: 200px;
    }

    .popup-title {
        font-size: 16px;
        font-weight: 600;
        margin-bottom: 8px;
        color: #1a1a2e;
    }

    .popup-meta {
        display: flex;
        gap: 12px;
        font-size: 13px;
        color: #64748b;
        margin-bottom: 8px;
    }

    .popup-location {
        font-size: 13px;
        color: #475569;
        margin-bottom: 12px;
    }

    .popup-link {
        display: inline-block;
        padding: 6px 14px;
        background: linear-gradient(135deg, #6366f1, #ec4899);
        color: white;
        border-radius: 20px;
        font-size: 13px;
        font-weight: 500;
        text-decoration: none;
    }

    @keyframes pulse {
        0% { transform: scale(1); opacity: 0.4; }
        50% { transform: scale(1.5); opacity: 0.2; }
        100% { transform: scale(1); opacity: 0.4; }
    }
`;
document.head.appendChild(markerStyles);