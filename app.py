from flask import Flask, render_template, redirect, request, session, url_for, flash, jsonify
import requests
import os
from werkzeug.utils import secure_filename
import tempfile
from datetime import datetime
from config import Config

app = Flask(__name__)
app.config.from_object(Config)
app.config['MAX_CONTENT_LENGTH'] = 1 * 1024 * 1024 * 1024 
app.config['UPLOAD_FOLDER'] = tempfile.gettempdir()
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'mp4', 'mov'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login')
def login():
    auth_url = f"https://www.facebook.com/v23.0/dialog/oauth?client_id={app.config['APP_ID']}&redirect_uri={app.config['REDIRECT_URI']}&scope=email,public_profile,pages_show_list,pages_read_engagement,pages_manage_posts,pages_manage_metadata,business_management"
    return redirect(auth_url)

@app.route('/callback')
def callback():
    code = request.args.get('code')
    
    if not code:
        flash('Authorization failed', 'danger')
        return redirect(url_for('index'))
    
    token_url = "https://graph.facebook.com/v23.0/oauth/access_token"
    params = {
        'client_id': app.config['APP_ID'],
        'redirect_uri': app.config['REDIRECT_URI'],
        'client_secret': app.config['APP_SECRET'],
        'code': code
    }

    try:
        response = requests.get(token_url, params=params)
        data = response.json()
        
        if 'access_token' not in data:
            flash('Token exchange failed', 'danger')
            return redirect(url_for('index'))
        
        access_token = data['access_token']
        session['access_token'] = access_token
        
        pages_url = "https://graph.facebook.com/v23.0/me/accounts"
        pages_response = requests.get(pages_url, params={'access_token': access_token})
        pages_data = pages_response.json()
        
        if 'data' in pages_data:
            session['pages'] = pages_data['data']
            return redirect(url_for('select_page'))
        else:
            flash('Failed to retrieve pages', 'danger')
            return redirect(url_for('index'))
            
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')
        return redirect(url_for('index'))

@app.route('/select_page')
def select_page():
    if 'pages' not in session:
        return redirect(url_for('login'))
    
    return render_template('select_page.html', pages=session['pages'])

@app.route('/set_page/<page_id>')
def set_page(page_id):
    if 'pages' not in session:
        return redirect(url_for('login'))
    
    for page in session['pages']:
        if page['id'] == page_id:
            session['page_id'] = page_id
            session['page_access_token'] = page['access_token']
            print(page['access_token'])
            session['page_name'] = page['name']
            flash(f'Successfully selected {page["name"]}', 'success')
            return redirect(url_for('dashboard'))
    
    flash('Page not found', 'danger')
    return redirect(url_for('select_page'))

@app.route('/dashboard')
def dashboard():
    if 'page_access_token' not in session:
        return redirect(url_for('login'))
    
    page_id = session['page_id']
    page_info_url = f"https://graph.facebook.com/v23.0/{page_id}"
    page_info_params = {
        'fields': 'name,fan_count',
        'access_token': session['page_access_token']
    }
    
    try:
        page_info_response = requests.get(page_info_url, params=page_info_params)
        page_info = page_info_response.json()
        page_name = page_info.get('name', 'Unknown Page')
        fan_count = page_info.get('fan_count', 0)
        
        return render_template('dashboard.html', 
                             page_name=page_name, 
                             fan_count=fan_count)
    except Exception as e:
        flash(f'Error retrieving page info: {str(e)}', 'danger')
        return render_template('dashboard.html', 
                             page_name=session.get('page_name', 'Unknown Page'), 
                             fan_count=0)

@app.route('/view_posts')
def view_posts():
    if 'page_access_token' not in session:
        return redirect(url_for('login'))
    
    page_id = session['page_id']
    page_token = session['page_access_token']
    
    posts_url = f"https://graph.facebook.com/v23.0/{page_id}/posts?access_token={page_token}&debug=all&format=json&method=get&origin_graph_explorer=1&pretty=0&suppress_http_code=1&transport=cors@limit=10"

    try:
        response = requests.get(posts_url)
        posts_data = response.json()
        
        print("Facebook API Response:", posts_data)
        
        if 'error' in posts_data:
            error_msg = posts_data['error'].get('message', 'Unknown API error')
            error_type = posts_data['error'].get('type', 'Unknown')
            error_code = posts_data['error'].get('code', 'Unknown')
            
            flash(f'Facebook API Error ({error_type}, code {error_code}): {error_msg}', 'danger')
            return render_template('view_posts.html', 
                                 posts=[], 
                                 page_name=session.get('page_name', 'Unknown Page'),
                                 api_error=posts_data['error'])
        
        posts = []
        if 'data' in posts_data:
            for post in posts_data['data']:
                created_time = post.get('created_time', '')
                try:
                    post_date = datetime.strptime(created_time, '%Y-%m-%dT%H:%M:%S%z')
                    formatted_date = post_date.strftime('%B %d, %Y at %I:%M %p')
                except:
                    formatted_date = created_time
                
                posts.append({
                    'id': post.get('id'),
                    'message': post.get('message', 'No message'),
                    'created_time': formatted_date,
                    'likes': post.get('likes', {}).get('summary', {}).get('total_count', 0),
                    'comments': post.get('comments', {}).get('summary', {}).get('total_count', 0)
                })
        
        return render_template('view_posts.html', 
                             posts=posts, 
                             page_name=session.get('page_name', 'Unknown Page'))
        
    except Exception as e:
        print("Error:", str(e)) 
        flash(f'Error retrieving posts: {str(e)}', 'danger')
        return redirect(url_for('dashboard'))
    

@app.route('/create_post', methods=['GET', 'POST'])
def create_post():
    if 'page_access_token' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        message = request.form.get('message')
        media_file = request.files.get('media')
        schedule_post = request.form.get('schedule_post') == 'on'
        schedule_date = request.form.get('schedule_date')
        schedule_time = request.form.get('schedule_time')
        
        if not message and not media_file:
            flash('Please provide either a message or media file', 'danger')
            return render_template('create_post.html')
        
        page_id = session['page_id']
        page_token = session['page_access_token']
        
        try:
            if media_file and allowed_file(media_file.filename):
                filename = secure_filename(media_file.filename)
                file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                media_file.save(file_path)
                
                file_ext = filename.rsplit('.', 1)[1].lower()
                is_video = file_ext in {'mp4', 'mov'}
                
                if is_video:
                    endpoint = f"https://graph.facebook.com/v23.0/{page_id}/videos"
                    files = {'source': (filename, open(file_path, 'rb'))}
                else:
                    endpoint = f"https://graph.facebook.com/v23.0/{page_id}/photos"
                    files = {'source': (filename, open(file_path, 'rb'))}
                
                params = {
                    'access_token': page_token,
                    'published': 'true'
                }
                
                if message:
                    params['message'] = message
                
                if schedule_post and schedule_date and schedule_time:
                    from datetime import datetime
                    scheduled_time = f"{schedule_date}T{schedule_time}:00"
                    params['published'] = 'false'
                    params['scheduled_publish_time'] = str(int(datetime.strptime(scheduled_time, '%Y-%m-%dT%H:%M:%S').timestamp()))
                
                if is_video:
                    response = requests.post(
                        endpoint,
                        params=params,
                        files=files,
                        timeout=300  
                    )
                else:
                    response = requests.post(
                        endpoint,
                        params=params,
                        files=files
                    )
                
                os.remove(file_path)
                
            else:
                endpoint = f"https://graph.facebook.com/v23.0/{page_id}/feed"
                params = {
                    'message': message,
                    'access_token': page_token
                }
                
                if schedule_post and schedule_date and schedule_time:
                    from datetime import datetime
                    scheduled_time = f"{schedule_date}T{schedule_time}:00"
                    params['published'] = 'false'
                    params['scheduled_publish_time'] = str(int(datetime.strptime(scheduled_time, '%Y-%m-%dT%H:%M:%S').timestamp()))
                
                response = requests.post(endpoint, params=params)
            
            result = response.json()
            
            if 'id' in result:
                action = "scheduled" if schedule_post else "published"
                flash(f'Post {action} successfully!', 'success')
                return redirect(url_for('view_posts'))
            else:
                error_msg = result.get('error', {}).get('message', 'Unknown error occurred')
                flash(f'Error creating post: {error_msg}', 'danger')
                return render_template('create_post.html')
            
        except Exception as e:
            flash(f'Error: {str(e)}', 'danger')
            return render_template('create_post.html')
    
    return render_template('create_post.html')

@app.route('/update_post/<post_id>', methods=['POST'])
def update_post(post_id):
    if 'page_access_token' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'})
    
    try:
        data = request.get_json()
        new_message = data.get('message')
        
        if not new_message:
            return jsonify({'success': False, 'error': 'Message is required'})
        
        page_token = session['page_access_token']
        update_url = f"https://graph.facebook.com/v23.0/{post_id}"
        
        params = {
            'message': new_message,
            'access_token': page_token
        }
        
        response = requests.post(update_url, params=params)
        result = response.json()
        
        if 'error' in result:
            return jsonify({'success': False, 'error': result['error']['message']})
        
        return jsonify({'success': True, 'message': 'Post updated successfully'})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/delete_post/<post_id>', methods=['DELETE'])
def delete_post(post_id):
    if 'page_access_token' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'})
    
    try:
        page_token = session['page_access_token']
        delete_url = f"https://graph.facebook.com/v23.0/{post_id}"
        
        params = {
            'access_token': page_token
        }
        
        response = requests.delete(delete_url, params=params)
        result = response.json()
        
        if 'error' in result:
            return jsonify({'success': False, 'error': result['error']['message']})
        
        return jsonify({'success': True, 'message': 'Post deleted successfully'})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/debug/posts')
def debug_posts():
    if 'page_access_token' not in session:
        return jsonify({'error': 'Not authenticated'})
    
    page_id = session.get('page_id')
    page_token = session.get('page_access_token')
    user_token = session.get('access_token')
    
    if not page_id or not page_token:
        return jsonify({'error': 'Page not selected or token missing'})
    
    endpoints = {
        'page_info': f'https://graph.facebook.com/v23.0/{page_id}?fields=name,fan_count,is_published,is_webhooks_subscribed&access_token={page_token}',
        'page_posts': f'https://graph.facebook.com/v23.0/{page_id}/posts?fields=id,message,created_time&access_token={page_token}&limit=5',
        'page_feed': f'https://graph.facebook.com/v23.0/{page_id}/feed?access_token={page_token}&limit=5',
        'user_accounts': f'https://graph.facebook.com/v23.0/me/accounts?access_token={user_token}',
        'token_info': f'https://graph.facebook.com/debug_token?input_token={page_token}&access_token={app.config["APP_ID"]}|{app.config["APP_SECRET"]}'
    }
    
    results = {}
    for name, url in endpoints.items():
        try:
            response = requests.get(url)
            results[name] = {
                'status_code': response.status_code,
                'url': url,
                'response': response.json() if response.status_code == 200 else f'Error: {response.text}'
            }
        except Exception as e:
            results[name] = {'error': str(e), 'url': url}
    
    return jsonify(results)

@app.route('/debug')
def debug(): 
    if 'page_access_token' not in session:
        return redirect(url_for('login'))
    
    return render_template('debug.html', 
                         page_id=session.get('page_id'),
                         page_name=session.get('page_name'))


@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)