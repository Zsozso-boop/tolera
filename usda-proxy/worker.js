/* Optional Cloudflare Worker: keeps the free USDA FoodData Central API key off the phone.
   Setup: create a Worker, paste this file, add the secret FDC_API_KEY (free key: https://fdc.nal.usda.gov/api-key-signup).
   The app calls:  https://<your-worker>.workers.dev/?q=apple raw */
const NUM = { fructose: '212', glucose: '211', sucrose: '210', sugars: '269', fiber: '291', fat: '204' };
export default {
  async fetch(request, env) {
    const cors = { 'Access-Control-Allow-Origin': '*', 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'public, max-age=86400' };
    const q = new URL(request.url).searchParams.get('q');
    if (!q || q.length > 100) return new Response(JSON.stringify({ error: 'q' }), { status: 400, headers: cors });
    const url = 'https://api.nal.usda.gov/fdc/v1/foods/search?api_key=' + env.FDC_API_KEY +
      '&query=' + encodeURIComponent(q) + '&dataType=' + encodeURIComponent('Foundation,SR Legacy') + '&pageSize=1';
    const r = await fetch(url);
    if (!r.ok) return new Response(JSON.stringify({ error: 'upstream', status: r.status }), { status: 502, headers: cors });
    const j = await r.json(); const f = j.foods && j.foods[0];
    if (!f) return new Response(JSON.stringify({}), { headers: cors });
    const nutrients = {};
    for (const [k, n] of Object.entries(NUM)) {
      const hit = (f.foodNutrients || []).find(x => String(x.nutrientNumber) === n);
      if (hit && typeof hit.value === 'number') nutrients[k] = hit.value;
    }
    return new Response(JSON.stringify({ description: f.description, fdcId: f.fdcId, dataType: f.dataType, nutrients }), { headers: cors });
  }
};
