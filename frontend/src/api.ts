export type HazardItem = {
  region: string
  hazard: string
  risk_score: number
  risk_level: 'Low'|'Medium'|'High'|'Critical'
  features: { temperature:number; humidity:number; wind_speed:number; rainfall:number }
  allocation: Record<string, number|string>
}

const BACKEND = 'http://localhost:5000'

const dummyPredictions: HazardItem[] = [
  { region: 'Perth Metro', hazard: 'Bushfire', risk_score: 0.62, risk_level: 'High', features: {temperature: 38, humidity: 30, wind_speed: 32, rainfall: 0}, allocation: { fire_crews: 3 } },
  { region: 'Pilbara', hazard: 'Heatwave', risk_score: 1.0, risk_level: 'Critical', features: {temperature: 44, humidity: 18, wind_speed: 25, rainfall: 0}, allocation: { medical_staff: 4 } },
  { region: 'Kimberley', hazard: 'Cyclone', risk_score: 0.9, risk_level: 'Critical', features: {temperature: 31, humidity: 70, wind_speed: 95, rainfall: 20}, allocation: { emergency_crews: 2 } }
]

export async function fetchPredictions(): Promise<HazardItem[]> {
  try {
    const r = await fetch(`${BACKEND}/api/predictions`)
    if (!r.ok) throw new Error('bad status')
    const j = await r.json()
    return (j.items ?? []) as HazardItem[]
  } catch {
    return dummyPredictions
  }
}

export async function fetchRegionsGeoJSON(): Promise<any> {
  try {
    const r = await fetch(`${BACKEND}/api/regions`)
    if (!r.ok) throw new Error('bad status')
    return await r.json()
  } catch {
    // Simple fallback boundaries matching backend dummy names
    return {
      type: 'FeatureCollection',
      features: [
        { type: 'Feature', properties: { name: 'Perth Metro', centroid_lat: -31.95, centroid_lon: 115.86 }, geometry: { type: 'Polygon', coordinates: [[[115.5,-32.3],[116.2,-32.3],[116.2,-31.6],[115.5,-31.6],[115.5,-32.3]]] } },
        { type: 'Feature', properties: { name: 'Pilbara', centroid_lat: -21.9, centroid_lon: 117.1 }, geometry: { type: 'Polygon', coordinates: [[[115.0,-23.5],[119.5,-23.5],[119.5,-20.5],[115.0,-20.5],[115.0,-23.5]]] } },
        { type: 'Feature', properties: { name: 'Kimberley', centroid_lat: -17.7, centroid_lon: 125.7 }, geometry: { type: 'Polygon', coordinates: [[[122.5,-18.8],[129.0,-18.8],[129.0,-14.5],[122.5,-14.5],[122.5,-18.8]]] } }
      ]
    }
  }
}
