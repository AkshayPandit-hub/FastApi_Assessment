from fastapi import FastAPI, status, HTTPException,Depends
import json
import schemas
from datetime import datetime,timezone
from model import Post
app = FastAPI()

file = "posts.json"

def read_json():
    try:
        with open(file, 'r') as f:
            data = json.load(f)
            
            if isinstance(data, dict):
                return [data] if data.get('id') else []
            return data if isinstance(data, list) else []
    except FileNotFoundError:
        return []
    except Exception as e:
        raise Exception("Error reading file {e}")

def write_json(data):
    with open(file, 'w') as f:
        json.dump(data, f, indent=2)


def find_post(post_id: int):
    data = read_json()
    for post in data:
        if post.get("id") == post_id:
            return post, data
    raise HTTPException(status_code=404, detail=f"Post with id {post_id} not found")

    
@app.post("/create_post", response_model=schemas.post_response)
def create_post(request: schemas.create_post_request):
    try:
        data = read_json()
        ts = datetime.now(timezone.utc).isoformat()
        
        if len(data) == 0:
            new_id = 1
        else:
            new_id = data[-1]["id"] + 1

        new_post = {
            "id": new_id,
            "user": request.user,
            "post": request.post,
            "created_at": ts,
            "updated_at": ts,
        }

        data.append(new_post)
        write_json(data)

        return schemas.post_response(
            status="SUCCESS",
            timestamp=ts,
            post_id=new_id,
        )
    except Exception as e:
        ts = datetime.now().timestamp()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating post: {str(e)}"
        )


@app.get("/posts")
def get_all_posts():
    try:
        data = read_json()
        if not data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No posts found"
            )
        return {"status": "SUCCESS", "data": data, "count": len(data)}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving posts: {str(e)}"
        )


@app.get("/posts/{post_id}")
def get_post(data = Depends(find_post)):
    post,file = data
    return post

@app.put("/update_post/{post_id}", response_model=schemas.post_response)
def update_post( request: schemas.create_post_request, payload = Depends(find_post)):
    
    post,data = payload
    if post['user'] != request.user:
        raise HTTPException(status_code=403, detail="You can only update your own posts")
    
    post["post"] = request.post
    post["updated_at"] = datetime.now(timezone.utc).isoformat()
    write_json(data)
    
    return schemas.post_response(
        status="SUCCESS", 
        timestamp=post["updated_at"], 
        post_id=post["id"])



@app.delete("/delete_post/{post_id}")
def delete_post(post_id: int):
    try:
        data = read_json()
        initial_length = len(data)
        
        data = [post for post in data if post["id"] != post_id]
        
        if len(data) == initial_length:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Post with id {post_id} not found"
            )
        
        write_json(data)
        
        return {
            "status": "SUCCESS",
            "message": f"Post with id {post_id} deleted successfully"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting post: {str(e)}"
        )
    