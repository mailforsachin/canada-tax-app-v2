from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse, FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from app.api.v2.tax_summary import router as tax_v2_router
from app.api.v2.tax_year_summary_api import router as tax_year_summary_router
from app.api.v2 import uploads as uploads_router_module
from app.api.api_v2 import api_v2_router
from app.api.v2.summary_ui import router as summary_ui_router
from app.api.auth import router as auth_router

app = FastAPI(
    title="Tax App V2",
    version="0.1.0",
)


@app.get("/")
def read_root():
    return {"status": "ok", "message": "Tax App V2 is running"}


# legacy redirect: /uploads?tax_year=2025 -> /app/uploads?tax_year=2025
@app.api_route("/uploads", methods=["GET", "HEAD"])
async def legacy_uploads_redirect(request: Request):
    tax_year = request.query_params.get("tax_year")
    if tax_year:
        return RedirectResponse(url=f"/app/uploads?tax_year={tax_year}", status_code=307)
    return RedirectResponse(url="/app/uploads", status_code=307)


# --- API routers ---
app.include_router(tax_v2_router, prefix="/api/v2")
app.include_router(tax_year_summary_router, prefix="/api/v2")
app.include_router(uploads_router_module.router, prefix="/api/v2")
app.include_router(api_v2_router)

# --- UI routers (existing summary page etc.) ---
app.include_router(summary_ui_router, tags=["summary-ui"])


# --- New white uploads UI at /app/uploads ---
@app.get("/app/uploads", response_class=HTMLResponse)
async def uploads_page(tax_year: int = 2025):
    # Very simple white UI that posts to /api/v2/uploads/*
    return f"""
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>Data uploads – Canada Tax App V2</title>
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <style>
    body {{
      font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      margin: 0;
      padding: 1.5rem;
      background: #f3f4f6;
      color: #111827;
    }}
    h1 {{
      font-size: 1.5rem;
      margin-bottom: 0.5rem;
    }}
    h2 {{
      font-size: 1.25rem;
      margin-top: 0;
      margin-bottom: 0.75rem;
    }}
    .muted {{
      color: #4b5563;
      font-size: 0.9rem;
    }}
    .card {{
      background: #ffffff;
      border-radius: 0.75rem;
      padding: 1rem 1.25rem;
      margin-bottom: 1rem;
      box-shadow: 0 1px 3px rgba(0,0,0,0.06);
    }}
    label {{
      font-size: 0.85rem;
      display: block;
      margin-bottom: 0.25rem;
    }}
    input, select {{
      background: #ffffff;
      border-radius: 0.5rem;
      border: 1px solid #d1d5db;
      padding: 0.4rem 0.6rem;
      color: #111827;
      width: 100%;
      box-sizing: border-box;
    }}
    input:focus, select:focus {{
      outline: none;
      border-color: #3b82f6;
      box-shadow: 0 0 0 1px #3b82f6;
    }}
    button {{
      margin-top: 0.5rem;
      padding: 0.5rem 1.1rem;
      border-radius: 0.5rem;
      border: none;
      font-weight: 500;
      cursor: pointer;
      background: #2563eb;
      color: #ffffff;
    }}
    button:disabled {{
      opacity: 0.6;
      cursor: default;
    }}
    .row {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 1rem;
      margin-top: 0.5rem;
      margin-bottom: 0.75rem;
    }}
    .status {{
      font-size: 0.85rem;
      margin-top: 0.4rem;
      min-height: 1.2em;
    }}
    .status.ok {{ color: #16a34a; }}
    .status.err {{ color: #dc2626; }}
    .section-title {{
      margin-top: 1rem;
      font-weight: 600;
    }}
    a {{
      color: #2563eb;
      text-decoration: none;
    }}
  </style>
</head>
<body>
  <h1>Data uploads</h1>
  <p class="muted">
    Upload your CSV files for employment income, rental income, property expenses, and other CRA items for <strong>{tax_year}</strong>.
    Each upload replaces previous data for this user and year for that category.
  </p>
  <p class="muted">
    <a href="/app/summary?tax_year={tax_year}">&larr; Back to summary</a>
  </p>

  <div class="card">
    <h2>Upload CSV</h2>
    <div class="row">
      <div>
        <label for="tax_year">Tax year</label>
        <input id="tax_year" name="tax_year" type="number" min="2000" value="{tax_year}" />
      </div>
      <div>
        <label for="upload_type">Upload type</label>
        <select id="upload_type" name="upload_type">
          <option value="employment">Employment income CSV</option>
          <option value="rental">Rental income CSV</option>
          <option value="expenses">Property expenses CSV</option>
          <option value="other-cra-items">Other CRA line items CSV</option>
        </select>
      </div>
    </div>

    <div class="row">
      <div>
        <label for="file">CSV file</label>
        <input id="file" name="file" type="file" accept=".csv" />
      </div>
    </div>

    <button id="upload-btn" type="button">Upload &amp; import</button>
    <div id="upload-status" class="status"></div>

    <div class="muted" style="margin-top:0.75rem;">
      <div class="section-title">Expected headers (minimal draft):</div>
      <ul>
        <li><strong>Rental:</strong> property_id, company_id, platform, unit_name, province_of_supply, start_date, end_date, nights, gross_payout, platform_fees, gst_collected, net_received, is_short_term</li>
        <li><strong>Employment:</strong> employer_id, start_date, end_date, gross_pay, income_tax_withheld, cpp_withheld, ei_withheld</li>
        <li><strong>Expenses:</strong> company_id, property_id, category, description, amount, year, month, occupants_count, owner_share_percent, business_use_percent, guest_only</li>
        <li><strong>Other CRA:</strong> line_number, description, amount, etc.</li>
      </ul>
    </div>
  </div>

  <script>
    const uploadBtn = document.getElementById("upload-btn");
    const statusEl = document.getElementById("upload-status");
    const fileInput = document.getElementById("file");
    const taxYearInput = document.getElementById("tax_year");
    const uploadTypeSelect = document.getElementById("upload_type");

    uploadBtn.addEventListener("click", async () => {{
      const taxYear = (taxYearInput.value || "").trim();
      const uploadType = uploadTypeSelect.value;
      const file = fileInput.files[0];

      if (!taxYear) {{
        statusEl.textContent = "Tax year is required.";
        statusEl.className = "status err";
        return;
      }}
      if (!file) {{
        statusEl.textContent = "Please choose a CSV file.";
        statusEl.className = "status err";
        return;
      }}

      const endpoint = `/api/v2/uploads/${{encodeURIComponent(uploadType)}}?tax_year=${{encodeURIComponent(taxYear)}}`;

      const formData = new FormData();
      formData.append("file", file);

      uploadBtn.disabled = true;
      statusEl.textContent = "Uploading and importing...";
      statusEl.className = "status";

      try {{
        const res = await fetch(endpoint, {{
          method: "POST",
          body: formData,
        }});

        const text = await res.text();
        let payload = null;
        try {{
          payload = JSON.parse(text);
        }} catch (e) {{}}

        if (!res.ok) {{
          statusEl.textContent = "Error " + res.status + ": " + (payload?.detail || text);
          statusEl.className = "status err";
          return;
        }}

        const rowsInserted = payload?.rows_inserted ?? "unknown";
        const uploadId = payload?.upload_id ?? "n/a";

        statusEl.textContent = "OK – upload_id=" + uploadId + ", rows_inserted=" + rowsInserted;
        statusEl.className = "status ok";
      }} catch (err) {{
        console.error(err);
        statusEl.textContent = "Unexpected error – check console / server logs.";
        statusEl.className = "status err";
      }} finally {{
        uploadBtn.disabled = false;
      }}
    }});
  </script>
</body>
</html>
    """


# --- Static + favicon ---
app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.get("/favicon.ico")
async def favicon():
    return FileResponse("app/static/favicon.ico")


# --- Sessions + auth ---
app.add_middleware(SessionMiddleware, secret_key="dev-secret-change-me")
app.include_router(auth_router)
