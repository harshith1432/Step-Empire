from sqlalchemy.orm import Session
from sqlalchemy import text
import models
from geoalchemy2.shape import from_shape, to_shape
from shapely.geometry import Point, Polygon, LineString
import uuid

def check_for_loop(db: Session, user_id: uuid.UUID, min_points: int = 5, tolerance_meters: float = 10.0):
    """
    Checks if the recent GPS logs of a user form a closed loop.
    Returns the polygon geometry if a loop is found, else None.
    """
    # Get last 50 logs for the user ordered by timestamp
    logs = db.query(models.GPSLog).filter(models.GPSLog.user_id == user_id).order_by(models.GPSLog.timestamp.desc()).limit(50).all()
    
    if len(logs) < min_points:
        return None

    # Reverse to get chronological order
    logs = logs[::-1]
    
    # Current point
    current_point = to_shape(logs[-1].location)
    
    # Check if current point is close to any previous point (excluding the last few points to avoid immediate self-triggers)
    for i in range(len(logs) - min_points):
        prev_point = to_shape(logs[i].location)
        # Calculate distance in meters (PostGIS ST_Distance conversion or shapely calculation)
        # Using a simple check for demo; in production with PostGIS we'd use ST_DistanceSphere
        
        # Query PostGIS directly for accuracy
        query = text("""
            SELECT ST_DistanceSphere(
                ST_SetSRID(ST_Point(:x1, :y1), 4326),
                ST_SetSRID(ST_Point(:x2, :y2), 4326)
            )
        """)
        distance = db.execute(query, {
            "x1": current_point.x, "y1": current_point.y,
            "x2": prev_point.x, "y2": prev_point.y
        }).scalar()

        if distance < tolerance_meters:
            # Loop found from index i to end
            loop_points = [(to_shape(p.location).x, to_shape(p.location).y) for p in logs[i:]]
            # Ensure the polygon is closed
            if loop_points[0] != loop_points[-1]:
                loop_points.append(loop_points[0])
            
            if len(loop_points) >= 4: # Polygon needs at least 4 points (3 + closed)
                try:
                    poly = Polygon(loop_points)
                    if poly.is_valid and poly.area > 0:
                        return poly
                except Exception:
                    continue
    
    return None

def create_territory(db: Session, user_id: uuid.UUID, poly: Polygon):
    """
    Creates a new territory and handles captures by clipping old territories.
    """
    # Calculate area using PostGIS
    query_area = text("SELECT ST_Area(ST_GeomFromText(:wkt, 4326)::geography)")
    area_size = db.execute(query_area, {"wkt": poly.wkt}).scalar()
    
    # Handle Captures: Clip existing territories that overlap with the new one
    # Find territories that intersect with the new polygon
    intersecting_territories = db.query(models.Territory).filter(
        text("ST_Intersects(polygon, ST_GeomFromText(:wkt, 4326))")
    ).params(wkt=poly.wkt).all()

    for old_t in intersecting_territories:
        if old_t.owner_id == user_id:
            continue # Don't clip your own land (or we could merge them later)
        
        # Clip the old territory: old_t.polygon = old_t.polygon - new_poly
        clip_query = text("""
            UPDATE territories 
            SET polygon = ST_Difference(polygon, ST_GeomFromText(:new_wkt, 4326)),
                area_size = ST_Area(ST_Difference(polygon, ST_GeomFromText(:new_wkt, 4326))::geography)
            WHERE id = :old_id
        """)
        db.execute(clip_query, {"new_wkt": poly.wkt, "old_id": old_t.id})
        
        # If the old territory became too small or empty, delete it
        # (This is handled by ST_Difference returning an empty geometry or very small area)
        # db.execute(text("DELETE FROM territories WHERE ST_IsEmpty(polygon) OR area_size < 1"))

    # Create the new territory
    new_territory = models.Territory(
        owner_id=user_id,
        polygon=from_shape(poly, srid=4326),
        area_size=area_size
    )
    db.add(new_territory)
    
    # Update user's total area
    user = db.query(models.User).filter(models.User.id == user_id).first()
    user.total_area_owned += area_size
    
    db.commit()
    db.refresh(new_territory)
    
    return new_territory
