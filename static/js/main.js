document.addEventListener('DOMContentLoaded', function () {
    // We expect the OWM_API_KEY to be available in a global variable set by the dashboard template.
    // OWM_API_KEY is defined in dashboard.html to be used here.
    const OWM_API_KEY = window.OWM_API_KEY; 

    // 1. Initialize the map with a view centered on India (but allowing global view)
    const map = L.map('map').setView([22.8, 81.8], 4);

    // 2. Base Layers (NASA Satellite and OSM Street Map)
    // const nasaGibsLayer = L.tileLayer('https://gibs-{s}.earthdata.nasa.gov/wmts/epsg3857/best/VIIRS_SNPP_CorrectedReflectance_TrueColor/default/GoogleMapsCompatible_Level9/{z}/{y}/{x}.jpg', {
    //     attribution: 'Imagery &copy; <a href="https://earthdata.nasa.gov/eosdis/daacs/gibs">NASA GIBS</a>',
    //     maxZoom: 9
    // }).addTo(map);
    // Tell the computer to calculate yesterday's date
    const d = new Date();
    d.setDate(d.getDate() - 1);
    const yesterday = d.toISOString().split('T')[0];

    // Load Yesterday's 100% completed NASA Map
    const nasaGibsLayer = L.tileLayer(`https://gibs-{s}.earthdata.nasa.gov/wmts/epsg3857/best/VIIRS_SNPP_CorrectedReflectance_TrueColor/default/${yesterday}/GoogleMapsCompatible_Level9/{z}/{y}/{x}.jpg`, {
        attribution: 'Imagery &copy; <a href="https://earthdata.nasa.gov/eosdis/daacs/gibs">NASA GIBS</a>',
        maxZoom: 9
    }).addTo(map);

    const osmLayer = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
    });

    // --- REAL-TIME DATA LAYERS ---
    
    // Earthquake Layer (Global View)
    const earthquakeLayer = L.geoJSON(null, {
        pointToLayer: function (feature, latlng) {
            const magnitude = feature.properties.mag;
            return L.circleMarker(latlng, {
                radius: magnitude * 1.5,
                fillColor: "#dc3545", color: "#000", weight: 1, opacity: 1, fillOpacity: 0.8
            });
        },
        onEachFeature: function (feature, layer) {
            if (feature.properties && feature.properties.place) {
                layer.bindPopup(`<strong>Location:</strong> ${feature.properties.place}<br><strong>Magnitude:</strong> ${feature.properties.mag}`);
            }
        }
    });

    fetch('https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/2.5_day.geojson')
        .then(response => response.json())
        .then(data => {
            earthquakeLayer.addData(data);
            console.log("Map: Successfully loaded GLOBAL earthquake data.");
        })
        .catch(error => console.error('Map: Error loading earthquake data:', error));

    // Weather Layers (Conditional on API Key)
    let tempLayer, rainLayer, windLayer;
    if (OWM_API_KEY) {
        tempLayer = L.tileLayer(`https://tile.openweathermap.org/map/temp_new/{z}/{x}/{y}.png?appid=${OWM_API_KEY}`);
        rainLayer = L.tileLayer(`https://tile.openweathermap.org/map/precipitation_new/{z}/{x}/{y}.png?appid=${OWM_API_KEY}`);
        windLayer = L.tileLayer(`https://tile.openweathermap.org/map/wind_new/{z}/{x}/{y}.png?appid=${OWM_API_KEY}`);
    }

    // --- Get weather data on map click (Click-to-Query Feature) ---
    map.on('click', function(e) {
        if (!OWM_API_KEY) {
             L.popup().setLatLng(e.latlng).setContent("Cannot fetch weather data. OWM API Key is missing in System Settings.").openOn(map);
             return;
        }

        const wrappedLatLng = e.latlng.wrap(); 
        const lat = wrappedLatLng.lat;
        const lon = wrappedLatLng.lng;
        const apiUrl = `https://api.openweathermap.org/data/2.5/weather?lat=${lat}&lon=${lon}&appid=${OWM_API_KEY}&units=metric`;

        const popup = L.popup().setLatLng(e.latlng).setContent("Fetching weather data...").openOn(map);

        fetch(apiUrl)
            .then(response => response.json())
            .then(data => {
                if (data.cod === 200) {
                    const temp = data.main.temp;
                    const weatherDesc = data.weather[0].description;
                    const windSpeed = data.wind.speed;
                    const humidity = data.main.humidity;
                    const locationName = data.name || "N/A";

                    const content = `
                        <b>Location:</b> ${locationName}<br>
                        <b>Temperature:</b> ${temp}°C<br>
                        <b>Condition:</b> ${weatherDesc}<br>
                        <b>Wind Speed:</b> ${windSpeed} m/s<br>
                        <b>Humidity:</b> ${humidity}%
                    `;
                    popup.setContent(content);
                } else {
                    popup.setContent(`Could not fetch data: ${data.message}`);
                }
            })
            .catch(error => {
                console.error("Error fetching weather data:", error);
                popup.setContent("Failed to fetch weather data.");
            });
    });

    // --- LAYER CONTROL ---
    const baseMaps = {
        "Satellite (NASA)": nasaGibsLayer,
        "Street Map (OSM)": osmLayer
    };

    const overlayMaps = {
        "Earthquakes (Global)": earthquakeLayer,
    };
    
    // Add weather layers only if the API key is present
    if (OWM_API_KEY) {
        overlayMaps["Temperature"] = tempLayer;
        overlayMaps["Rainfall"] = rainLayer;
        overlayMaps["Wind Speed"] = windLayer;
    }


    L.control.layers(baseMaps, overlayMaps, { collapsed: false }).addTo(map);
    earthquakeLayer.addTo(map);
});















// document.addEventListener('DOMContentLoaded', function () {
//     // We expect the OWM_API_KEY to be available in a global variable set by the dashboard template.
//     const OWM_API_KEY = window.OWM_API_KEY; 

//     // 1. Initialize the map with a view centered on India (but allowing global view)
//     const map = L.map('map').setView([22.8, 81.8], 4);

//     // 2. Base Layers (Esri Seamless Satellite and OSM Street Map)
//     const esriSatelliteLayer = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
//         attribution: 'Tiles &copy; Esri &mdash; Source: Esri, i-cubed, USDA, USGS, AEX, GeoEye, Getmapping, Aerogrid, IGN, IGP, UPR-EGP',
//         maxZoom: 18
//     }).addTo(map);

//     const osmLayer = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
//         attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
//     });

//     // --- REAL-TIME DATA LAYERS ---
    
//     // Earthquake Layer (Global View)
//     const earthquakeLayer = L.geoJSON(null, {
//         pointToLayer: function (feature, latlng) {
//             const magnitude = feature.properties.mag;
//             return L.circleMarker(latlng, {
//                 radius: magnitude * 1.5,
//                 fillColor: "#dc3545", color: "#000", weight: 1, opacity: 1, fillOpacity: 0.8
//             });
//         },
//         onEachFeature: function (feature, layer) {
//             if (feature.properties && feature.properties.place) {
//                 layer.bindPopup(`<strong>Location:</strong> ${feature.properties.place}<br><strong>Magnitude:</strong> ${feature.properties.mag}`);
//             }
//         }
//     });

//     fetch('https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/2.5_day.geojson')
//         .then(response => response.json())
//         .then(data => {
//             earthquakeLayer.addData(data);
//             console.log("Map: Successfully loaded GLOBAL earthquake data.");
//         })
//         .catch(error => console.error('Map: Error loading earthquake data:', error));

//     // Weather Layers (Conditional on API Key)
//     let tempLayer, rainLayer, windLayer;
//     if (OWM_API_KEY) {
//         tempLayer = L.tileLayer(`https://tile.openweathermap.org/map/temp_new/{z}/{x}/{y}.png?appid=${OWM_API_KEY}`);
//         rainLayer = L.tileLayer(`https://tile.openweathermap.org/map/precipitation_new/{z}/{x}/{y}.png?appid=${OWM_API_KEY}`);
//         windLayer = L.tileLayer(`https://tile.openweathermap.org/map/wind_new/{z}/{x}/{y}.png?appid=${OWM_API_KEY}`);
//     }

//     // --- Get weather data on map click (Click-to-Query Feature) ---
//     map.on('click', function(e) {
//         if (!OWM_API_KEY) {
//              L.popup().setLatLng(e.latlng).setContent("Cannot fetch weather data. OWM API Key is missing in System Settings.").openOn(map);
//              return;
//         }

//         const wrappedLatLng = e.latlng.wrap(); 
//         const lat = wrappedLatLng.lat;
//         const lon = wrappedLatLng.lng;
//         const apiUrl = `https://api.openweathermap.org/data/2.5/weather?lat=${lat}&lon=${lon}&appid=${OWM_API_KEY}&units=metric`;

//         const popup = L.popup().setLatLng(e.latlng).setContent("Fetching weather data...").openOn(map);

//         fetch(apiUrl)
//             .then(response => response.json())
//             .then(data => {
//                 if (data.cod === 200) {
//                     const temp = data.main.temp;
//                     const weatherDesc = data.weather[0].description;
//                     const windSpeed = data.wind.speed;
//                     const humidity = data.main.humidity;
//                     const locationName = data.name || "N/A";

//                     const content = `
//                         <b>Location:</b> ${locationName}<br>
//                         <b>Temperature:</b> ${temp}°C<br>
//                         <b>Condition:</b> ${weatherDesc}<br>
//                         <b>Wind Speed:</b> ${windSpeed} m/s<br>
//                         <b>Humidity:</b> ${humidity}%
//                     `;
//                     popup.setContent(content);
//                 } else {
//                     popup.setContent(`Could not fetch data: ${data.message}`);
//                 }
//             })
//             .catch(error => {
//                 console.error("Error fetching weather data:", error);
//                 popup.setContent("Failed to fetch weather data.");
//             });
//     });

//     // --- LAYER CONTROL ---
//     const baseMaps = {
//         "Satellite (Seamless)": esriSatelliteLayer,
//         "Street Map (OSM)": osmLayer
//     };

//     const overlayMaps = {
//         "Earthquakes (Global)": earthquakeLayer,
//     };
    
//     // Add weather layers only if the API key is present
//     if (OWM_API_KEY) {
//         overlayMaps["Temperature"] = tempLayer;
//         overlayMaps["Rainfall"] = rainLayer;
//         overlayMaps["Wind Speed"] = windLayer;
//     }

//     L.control.layers(baseMaps, overlayMaps, { collapsed: false }).addTo(map);
//     earthquakeLayer.addTo(map);
// });