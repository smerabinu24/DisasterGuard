import { useEffect, useMemo, useRef, useState } from 'react'
import { MapContainer, TileLayer, GeoJSON, useMap } from 'react-leaflet'
import type { GeoJSON as GeoJSONType } from 'geojson'
import L from 'leaflet'
import { fetchPredictions, fetchRegionsGeoJSON, type HazardItem } from './api'

const hazardOptions = ['All','Bushfire','Flood','Cyclone','Storm','Heatwave','Earthquake','Tsunami'] as const

type HazardFilter = typeof hazardOptions[number]

type RegionIndex = {
  [region: string]: { layer: L.GeoJSON<any> | null }
}

const hazardIcons: Record<string, string> = {
  Bushfire: '🔥',
  Flood: '🌊',
  Cyclone: '🌀',
  Storm: '⛈️',
  Heatwave: '🌡️',
  Earthquake: '🌋',
  Tsunami: '🌊',
}

function FlyToRegion({ center }:{ center: [number,number] | null }){
  const map = useMap()
  useEffect(()=>{ if(center){ map.flyTo(center, 6, { duration: 0.6 }) } },[center])
  return null
}

function riskClass(level: HazardItem['risk_level']): string{
  return level.toLowerCase()
}

function PredictionExplanation({ isOpen, onClose }: { isOpen: boolean; onClose: () => void }) {
  if (!isOpen) return null

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal" onClick={e => e.stopPropagation()}>
        <div className="modal-header">
          <h3>How Hazards Are Predicted</h3>
          <button className="close-btn" onClick={onClose}>×</button>
        </div>
        <div className="modal-content">
          <div className="prediction-method">
            <h4>🔥 Bushfire Risk</h4>
            <p>Uses Machine Learning (RandomForest) trained on historical data:</p>
            <ul>
              <li><strong>Temperature:</strong> Max hourly temperature for tomorrow</li>
              <li><strong>Humidity:</strong> Mean relative humidity for tomorrow</li>
              <li><strong>Wind Speed:</strong> Max wind speed for tomorrow</li>
              <li><strong>Rainfall:</strong> Total precipitation for tomorrow</li>
            </ul>
            <p>Model predicts probability (0-1) based on weather patterns that historically led to fires.</p>
          </div>
          <div className="prediction-method">
            <h4>🌊 Flood Risk</h4>
            <p>Based on rainfall forecast:</p>
            <ul>
              <li>Risk = min(1.0, rainfall_mm / 150mm)</li>
              <li>Heavy rain &gt; 100mm triggers resource allocation</li>
            </ul>
          </div>
          <div className="prediction-method">
            <h4>🌀 Cyclone/Storm Risk</h4>
            <p>Based on wind speed forecast:</p>
            <ul>
              <li>High risk when wind &gt; 80 km/h</li>
              <li>Triggers emergency crew allocation</li>
            </ul>
          </div>
          <div className="prediction-method">
            <h4>🌡️ Heatwave Risk</h4>
            <p>Based on temperature forecast:</p>
            <ul>
              <li>High risk when temperature &gt; 40°C</li>
              <li>Triggers medical staff allocation</li>
            </ul>
          </div>
          <div className="prediction-method">
            <h4>🌋 Earthquake/Tsunami</h4>
            <p>Monitoring only - no prediction possible with current data sources.</p>
          </div>
          <div className="data-source">
            <h4>📡 Data Sources</h4>
            <p><strong>Weather:</strong> Open-Meteo API (hourly forecasts)</p>
            <p><strong>Time Zone:</strong> Australia/Perth (local time)</p>
            <p><strong>Update Frequency:</strong> Every API call (real-time)</p>
          </div>
        </div>
      </div>
    </div>
  )
}

function ResourceAllocation({ allocation }: { allocation: any }) {
  if (!allocation || Object.keys(allocation).length === 0) return null

  return (
    <div className="resource-allocation">
      <div className="allocation-header">
        <span className="allocation-label">Resource Allocation</span>
        <span className="priority-badge">{allocation.priority || 'Standard'}</span>
      </div>
      
      {allocation.personnel && (
        <div className="allocation-section">
          <div className="section-title">👥 Personnel</div>
          <div className="resource-grid">
            {Object.entries(allocation.personnel).map(([role, count]) => (
              <div key={role} className="resource-item">
                <span className="resource-role">{role.replace('_', ' ')}</span>
                <span className="resource-count">{count}</span>
              </div>
            ))}
          </div>
        </div>
      )}
      
      {allocation.vehicles && (
        <div className="allocation-section">
          <div className="section-title">🚗 Vehicles</div>
          <div className="resource-grid">
            {Object.entries(allocation.vehicles).map(([type, count]) => (
              <div key={type} className="resource-item">
                <span className="resource-role">{type.replace('_', ' ')}</span>
                <span className="resource-count">{count}</span>
              </div>
            ))}
          </div>
        </div>
      )}
      
      {allocation.equipment && (
        <div className="allocation-section">
          <div className="section-title">🛠️ Equipment</div>
          <div className="resource-grid">
            {Object.entries(allocation.equipment).map(([item, count]) => (
              <div key={item} className="resource-item">
                <span className="resource-role">{item.replace('_', ' ')}</span>
                <span className="resource-count">{count}</span>
              </div>
            ))}
          </div>
        </div>
      )}
      
      <div className="allocation-footer">
        <div className="response-info">
          <span className="response-time">⏱️ {allocation.response_time}</span>
          <span className="duration">⏳ {allocation.estimated_duration}</span>
        </div>
        {allocation.evacuation_required && (
          <div className="evacuation-warning">🚨 Evacuation Required</div>
        )}
      </div>
    </div>
  )
}

export default function App(){
  const [regions, setRegions] = useState<GeoJSONType | null>(null)
  const [items, setItems] = useState<HazardItem[]>([])
  const [filter, setFilter] = useState<HazardFilter>('All')
  const [sortBy, setSortBy] = useState<'risk'|'region'>('risk')
  const [highlightRegion, setHighlightRegion] = useState<string | null>(null)
  const [flyCenter, setFlyCenter] = useState<[number,number] | null>(null)
  const [showExplanation, setShowExplanation] = useState(false)
  const [expandedRegions, setExpandedRegions] = useState<Set<string>>(new Set())

  const regionLayers = useRef<RegionIndex>({})

  useEffect(()=>{ (async()=>{
    const [geo, preds] = await Promise.all([fetchRegionsGeoJSON(), fetchPredictions()])
    setRegions(geo)
    setItems(preds)
  })() },[])

  // Group items by region for consolidated view
  const groupedByRegion = useMemo(() => {
    const grouped: Record<string, HazardItem[]> = {}
    items.forEach(item => {
      if (!grouped[item.region]) {
        grouped[item.region] = []
      }
      grouped[item.region].push(item)
    })
    return grouped
  }, [items])

  // Get highest risk hazard per region for consolidated view
  const consolidatedItems = useMemo(() => {
    return Object.entries(groupedByRegion).map(([region, hazards]) => {
      const highestRisk = hazards.reduce((max, current) => 
        current.risk_score > max.risk_score ? current : max
      )
      return {
        ...highestRisk,
        totalHazards: hazards.length,
        allHazards: hazards
      }
    })
  }, [groupedByRegion])

  const filtered = useMemo(()=>{
    if (filter === 'All') {
      return consolidatedItems
    }
    return items.filter(i => i.hazard === filter)
  },[items, filter, consolidatedItems])

  const sorted = useMemo(()=>{
    return [...filtered].sort((a,b)=> sortBy==='region' ? a.region.localeCompare(b.region) : (b.risk_score - a.risk_score))
  },[filtered, sortBy])

  function onRegionClick(name: string, center?: [number,number]){
    setHighlightRegion(name)
    if(center) setFlyCenter(center)
  }

  function toggleRegionExpansion(region: string) {
    const newExpanded = new Set(expandedRegions)
    if (newExpanded.has(region)) {
      newExpanded.delete(region)
    } else {
      newExpanded.add(region)
    }
    setExpandedRegions(newExpanded)
  }

  function onEachFeature(feature: any, layer: L.Layer){
    const name = feature?.properties?.name as string
    if(!name) return
    layer.on('click', () => {
      const c = (layer as any).getBounds().getCenter()
      onRegionClick(name, [c.lat, c.lng])
    })
    regionLayers.current[name] = { layer: layer as any }
  }

  function styleFeature(feature: any){
    const name = feature?.properties?.name as string
    const isHi = highlightRegion === name
    return {
      color: isHi ? '#3b82f6' : '#334155',
      weight: isHi ? 3 : 1,
      fillColor: '#0f172a',
      fillOpacity: 0.3,
    }
  }

  function renderCard(item: HazardItem & { totalHazards?: number; allHazards?: HazardItem[] }, idx: number) {
    const cls = `badge ${riskClass(item.risk_level)}`
    const isExpanded = expandedRegions.has(item.region)
    const showExpandButton = filter === 'All' && item.totalHazards && item.totalHazards > 1

    return (
      <div key={idx}>
        <div className={`card ${highlightRegion===item.region ? 'highlight' : ''}`} onClick={()=>onRegionClick(item.region)}>
          <div className="row">
            <span className="region-name">{item.region}</span>
            <span className={cls}>{item.risk_level}</span>
          </div>
          <div className="row">
            <span className="hazard-type">
              {hazardIcons[item.hazard] ?? ''} {item.hazard}
              {showExpandButton && (
                <span className="hazard-count"> ({item.totalHazards} hazards)</span>
              )}
            </span>
            <span className="risk-percentage">{(item.risk_score*100).toFixed(0)}%</span>
          </div>
          <div className="row">
            <span className="features-label">Weather Conditions</span>
            <span className="features-value">
              {item.features.temperature.toFixed(1)}°C / {item.features.wind_speed.toFixed(1)} km/h / {item.features.rainfall.toFixed(1)} mm
            </span>
          </div>
          
          <ResourceAllocation allocation={item.allocation} />
          
          {showExpandButton && (
            <div className="row">
              <button 
                className="expand-btn"
                onClick={(e) => {
                  e.stopPropagation()
                  toggleRegionExpansion(item.region)
                }}
              >
                {isExpanded ? '▼' : '▶'} Show All Hazards
              </button>
            </div>
          )}
        </div>
        
        {/* Expanded hazards for this region */}
        {isExpanded && item.allHazards && (
          <div className="expanded-hazards">
            {item.allHazards.map((hazard, hazardIdx) => {
              if (hazard.hazard === item.hazard) return null // Skip the main one already shown
              const hazardCls = `badge ${riskClass(hazard.risk_level)}`
              
              return (
                <div key={hazardIdx} className="sub-card">
                  <div className="row">
                    <span className="hazard-type">
                      {hazardIcons[hazard.hazard] ?? ''} {hazard.hazard}
                    </span>
                    <span className={hazardCls}>{hazard.risk_level}</span>
                  </div>
                  <div className="row">
                    <span className="risk-percentage">{(hazard.risk_score*100).toFixed(0)}%</span>
                  </div>
                  
                  <ResourceAllocation allocation={hazard.allocation} />
                </div>
              )
            })}
          </div>
        )}
      </div>
    )
  }

  return (
    <div className="app">
      <div className="map-wrap">
        <MapContainer className="map" center={[-25.5, 121]} zoom={4} minZoom={3} maxZoom={12} zoomControl={true}>
          <TileLayer url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png" attribution="&copy; OpenStreetMap contributors &copy; CARTO" />
          {regions && (
            <GeoJSON data={regions as any} onEachFeature={onEachFeature} style={styleFeature}/>
          )}
          <FlyToRegion center={flyCenter}/>
        </MapContainer>
      </div>
      <div className="sidebar">
        <div className="header">
          <div className="title">DFES Predictive Console</div>
          <div className="subtitle">Western Australia Emergency Response Planning</div>
          <div className="controls">
            <select className="select" value={filter} onChange={e=>setFilter(e.target.value as HazardFilter)}>
              {hazardOptions.map(h => <option key={h} value={h}>{h}</option>)}
            </select>
            <select className="select" value={sortBy} onChange={e=>setSortBy(e.target.value as any)}>
              <option value="risk">Sort: Highest Risk</option>
              <option value="region">Sort: Region</option>
            </select>
            <button className="info-btn" onClick={() => setShowExplanation(true)}>
              ℹ️ How It Works
            </button>
          </div>
        </div>
        <div className="cards">
          {sorted.map((item, idx) => renderCard(item, idx))}
        </div>
      </div>

      <PredictionExplanation isOpen={showExplanation} onClose={() => setShowExplanation(false)} />
    </div>
  )
}
