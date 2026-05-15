from fastapi import FastAPI, HTTPException
import sqlite3
import crud
from database import init_db, insert_lga_result
from fastapi import Request, Form
import models
from database import insert_new_pu_with_results
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, JSONResponse

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


def get_db_data(query, params=()):
    with sqlite3.connect("inec_data.db") as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]

# def get_chart_pu(pu_name: str):
#     # 1. Get the unique ID from the list of dictionaries
#     pu_id_result = get_db_data("SELECT uniqueid FROM polling_unit WHERE polling_unit_name = ?", (pu_name,))
    
#     if not pu_id_result:
#         return [], [] 
        
#     # Corrected extraction since row factory makes it a dict: {"uniqueid": value}
#     pu_id = pu_id_result[0]["uniqueid"] 
    
#     # 2. Get the results for that ID
#     results = get_db_data("SELECT party_abbreviation, party_score FROM announced_pu_results WHERE polling_unit_uniqueid = ?", (pu_id,))
    
#     # 3. Split into two clean lists for Chart.js
#     labels = [row["party_abbreviation"] for row in results] 
#     scores = [row["party_score"] for row in results] 
    
#     return labels, scores


@app.get("/", response_class=HTMLResponse)
async def read_index(request: Request):

    return templates.TemplateResponse(request= request,
                                      name= "index.html",
                                      context= {})



# 1. Get the list of unique polling units for the dropdown
# When a polling unit is selected, fetch the results for that unit
@app.get("/pus")
def get_pus():
    # Gets unique polling units for the dropdown
    return get_db_data("SELECT DISTINCT polling_unit_name FROM polling_unit")

# 2. Get the list of unique LGAs for the dropdown
# When an LGA is selected, get the sum of scores for each PU in LGA
# and the total score of the LGA should be displayed as well

@app.get("/lga")
def get_lgas():
    # Gets unique LGAs for the dropdown
    return get_db_data("SELECT DISTINCT lga_name FROM lga")

# @app.get("/data/{lga}")
# def get_chart_lga(lga: str):
#     '''Explicitly fetch and alias columns to ensure strict naming'''
#     return get_db_data("""
#         SELECT 
#             pu.polling_unit_name AS polling_unit_name, 
#             apr.party_abbreviation AS party_abbreviation, 
#             apr.party_score AS party_score
#         FROM announced_pu_results apr
#         JOIN polling_unit pu ON apr.polling_unit_uniqueid = pu.uniqueid
#         JOIN lga ON pu.lga_id = lga.lga_id
#         WHERE lga.lga_name = ?
#     """, (lga,))


def get_chart_pu(pu_name: str):
    # 1. Get the unique ID from the list of dictionaries
    pu_id_result = get_db_data("SELECT uniqueid FROM polling_unit WHERE polling_unit_name = ?", (pu_name,))
    
    if not pu_id_result:
        return [], [] 
        
    # FIX: Extract the integer ID using the key name from the row dictionary
    pu_id = pu_id_result[0]["uniqueid"] 
    
    # 2. Get the results for that ID
    results = get_db_data("SELECT party_abbreviation, party_score FROM announced_pu_results WHERE polling_unit_uniqueid = ?", (pu_id,))
    
    # 3. Split into two clean lists for Chart.js
    labels = [row["party_abbreviation"] for row in results] 
    scores = [row["party_score"] for row in results] 
    
    return labels, scores

def get_chart_lga(lga_name: str):
    # 1. Get the unique ID from the list of dictionaries
    lga_id_result = get_db_data("SELECT lga_id FROM lga WHERE lga_name = ?", (lga_name,))
    
    if not lga_id_result:
        return [], [] 
        
    # FIX: Extract the integer ID using the key name from the row dictionary
    lga_id = lga_id_result[0]["lga_id"] 
    
    # 2. Get the results for that ID
    results = get_db_data("""
        SELECT 
            DISTINCT polling_unit.polling_unit_name, SUM(announced_pu_results.party_score) 
        FROM announced_pu_results 
            JOIN polling_unit ON announced_pu_results.polling_unit_uniqueid = polling_unit.uniqueid
        WHERE polling_unit.lga_id = ?
    """, (lga_id,))
    
    # 3. Split into two clean lists for Chart.js
    labels = [row["polling_unit_name"] for row in results] 
    scores = [row["SUM(announced_pu_results.party_score)"] for row in results] 
    
    return labels, scores


# @app.get("/data/{lga}")
# def get_chart_lga(lga: str):
#     '''Get the LGA ID from the name, then fetch polling unit names and total scores'''
#     # 1. Resolve the LGA Name to an LGA ID
#     lga_id_result = get_db_data("SELECT lga_id FROM lga WHERE lga_name = ?", (lga,))
    
#     if not lga_id_result:
#         return [] # Return empty array if the LGA name doesn't match anything
        
#     lga_id = lga_id_result[0]["lga_id"]

#     # 2. Run the simple query using the single ID parameter
#     return get_db_data("""
#         SELECT 
#             pu.polling_unit_name AS name, 
#             SUM(apr.party_score) AS total_score
#         FROM announced_pu_results apr
#         JOIN polling_unit pu ON apr.polling_unit_uniqueid = pu.uniqueid
#         WHERE pu.lga_id = ?
#         GROUP BY pu.polling_unit_name
#     """, (lga_id,))

# 3. A page to store results for a new polling unit. 
# The form should have the LGA name, polling unit name, each party and score.




@app.get("/results/pu/{pu_id}")
async def get_single_pu_results(pu_id: int):
    # Logic: SELECT party_name, score FROM results WHERE pu_id = ...

    results = get_db_data("SELECT party_abbreviation, party_score FROM announced_pu_results WHERE polling_unit_uniqueid = ?", (pu_id,))

    if not results:
        return {"error": "No data found for this Polling Unit"}
    return results


@app.get("/wards")
def get_wards():
    # Gets unique wards for the dropdown
    return get_db_data("SELECT DISTINCT ward_name FROM ward")

@app.get("/wards/{lga}")
def get_wards_at_lga(lga: int):
    # can't quite figure out how to get the ward names based on the lga name, so I will just return all wards for now

    # Gets unique wards for the dropdown
    lga_id = get_db_data("SELECT lga_id FROM lga WHERE lga_name = ?", (lga,))

    return get_db_data("SELECT DISTINCT ward_name FROM ward WHERE lga_id = ?", (lga_id,))

@app.get("/data/{ward}")
def get_chart_ward(ward: str):
    # Gets values for the bar chart based on selection
    return get_db_data("SELECT party_abbreviation, party_score FROM announced_ward_results WHERE ward_name = ?", (ward,))

@app.get("/wards/{lga_id}")
def get_wards_by_lga(lga_id: int):
    return get_db_data("SELECT ward_id, ward_name FROM ward WHERE lga_id = ?", (lga_id,))

@app.get("/lga/id/{lga_name}")
def get_lga_id(lga_name: str):
    result = get_db_data("SELECT lga_id FROM lga WHERE lga_name = ?", (lga_name,))
    return result[0] if result else None


# CHARTING ON FRONTEND
@app.get("/api/pu-results")
async def api_pu_results(pu_name: str):
    """API endpoint called by JavaScript when the dropdown menu changes."""
    labels, scores = get_chart_pu(pu_name)
    return JSONResponse({"labels": labels, "scores": scores})

@app.get("/api/lga-results")
async def api_lga_results(lga_name: str):
    """API endpoint called by JavaScript when the dropdown menu changes."""
    labels, scores = get_chart_lga(lga_name)
    return JSONResponse({"labels": labels, "scores": scores})


#`result_id`, `lga_name`, `party_abbreviation`, `party_score`, 
# `entered_by_user`, `date_entered`, `user_ip_address`

# the frontend will give the list of parties to select
@app.post("/submit-polling-unit")
async def submit_pu_data(payload: models.NewPUResultSchema):
    # 1. Extract PU data into a dictionary for the DB function
    pu_info = {
        "pu_id": payload.pu_id,
        "ward_id": payload.ward_id,  # directly use ward_id
        "lga_id": payload.lga_id,
        "pu_number": payload.pu_number,
        "pu_name": payload.pu_name,
        "description": payload.description,
        "lat": payload.lat,
        "long": payload.long,
        "user": payload.entered_by
    }
    
    # 2. Call the database function
    success = insert_new_pu_with_results(pu_info, payload.party_scores)
    
    if not success:
        raise HTTPException(
            status_code=500, 
            detail="Internal Server Error: Could not save Polling Unit or Results."
        )
    
    return {"status": "success", "message": f"Results for {payload.pu_name} uploaded successfully!"}


@app.get("/results/lga/{lga_id}")
async def get_lga_aggregated_results(lga_id: int):
    # Logic: SELECT party_name, SUM(score) ... GROUP BY party_name
    totals = crud.get_lgas(lga_id)
    return totals


@app.get("/parties")
def get_parties():
    # Gets unique parties for the dropdown
    return get_db_data("SELECT DISTINCT party_abbreviation FROM announced_lga_results")

@app.get("/data/{parties}")
def get_chart_parties(party: str):
    # Gets values for the bar chart based on selection
    return get_db_data("SELECT label, value FROM announced_lga_results WHERE party_abbreviation = ?", (party,))




if __name__ == "__main__":
    init_db()  