# Facebook Page Manager

A Flask-based web application for managing Facebook Page posts, including creating, editing, and deleting posts with media attachments.

## Features

- **Facebook Authentication**: Secure login via Facebook OAuth
- **Page Management**: Select and manage multiple Facebook pages
- **Post Creation**: Create text posts with optional image or video attachments
- **Post Editing**: Modify existing posts directly from the dashboard
- **Post Deletion**: Remove unwanted posts from your page
- **Media Support**: Upload images (JPG, PNG, GIF) and videos (MP4, MOV)
- **Scheduling**: Schedule posts for future publication
- **Responsive UI**: Clean, Bootstrap-based interface that works on desktop and mobile

## Prerequisites

Before running this application, ensure you have:

- Python 3.8 or higher
- A Facebook Developer account
- A registered Facebook App with appropriate permissions
- A Facebook Page that you administer

## Installation

1. Clone the repository:

```bash
git clone <your-repository-url>
cd facebook-page-manager
```

2. Create a virtual environment and activate it:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Facebook App Configuration

1. Create a new app at [Facebook Developers](https://developers.facebook.com/)
2. Add the "Facebook Login" product to your app
3. Configure OAuth redirect URIs:
   - Add `http://localhost:5000/callback` for development
   - Add your production domain for live deployment
4. Request the following permissions:
   - `pages_show_list`
   - `pages_read_engagement`
   - `pages_manage_posts`
5. Submit your app for review to gain access to these permissions

## Configuration

1. Copy the `.env.example` file to `.env`:

```bash
cp .env.example .env
```

2. Update the `.env` file with your Facebook App credentials:

```env
APP_ID=your_facebook_app_id
APP_SECRET=your_facebook_app_secret
REDIRECT_URI=http://localhost:5000/callback
SECRET_KEY=your_random_secret_key
```

## Running the Application

1. Start the Flask development server:

```bash
flask run --port=5000
```

2. Open your browser and navigate to `http://localhost:5000`

3. Click "Login with Facebook" and grant the required permissions

4. Select the page you want to manage from the list

## Usage

### Creating Posts

1. Navigate to the "Create Post" page from the dashboard
2. Enter your post content in the text area
3. Optionally attach an image or video file
4. Choose to publish immediately or schedule for later
5. Click "Publish Post" to create your post

### Managing Posts

1. View all posts on the "View Posts" page
2. Click the "Edit" button to modify a post
3. Click the "Delete" button to remove a post
4. See engagement metrics (likes and comments) for each post

### Scheduling Posts

1. Check the "Schedule this post" option when creating a post
2. Select the date and time for publication
3. The post will be automatically published at the scheduled time

## Project Structure

```
facebook-page-manager/
│
├── app.py                 # Main Flask application
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables (not in version control)
│
├── static/
│   ├── css/
│   │   ├── style.css      # Main stylesheet
│   │   └── dashboard.css  # Dashboard-specific styles
│   └── js/
│       ├── script.js      # Main JavaScript functionality
│       └── create_post.js # Post creation specific JavaScript
│
└── templates/
    ├── base.html          # Base template
    ├── index.html         # Home page
    ├── login.html         # Login page
    ├── select_page.html   # Page selection
    ├── dashboard.html     # Main dashboard
    ├── view_posts.html    # Posts listing
    ├── create_post.html   # Post creation form
    ├── success.html       # Success messages
    └── error.html         # Error messages
```

## API Endpoints

| Endpoint                 | Method    | Description                   |
| ------------------------ | --------- | ----------------------------- |
| `/`                      | GET       | Home page                     |
| `/login`                 | GET       | Initiate Facebook OAuth login |
| `/callback`              | GET       | OAuth callback handler        |
| `/select_page`           | GET       | Display pages for selection   |
| `/set_page/<page_id>`    | GET       | Set the active page           |
| `/dashboard`             | GET       | Main dashboard                |
| `/view_posts`            | GET       | View page posts               |
| `/create_post`           | GET, POST | Create a new post             |
| `/update_post/<post_id>` | POST      | Update an existing post       |
| `/delete_post/<post_id>` | DELETE    | Delete a post                 |
| `/debug`                 | GET       | Debug information             |
| `/debug/posts`           | GET       | API debug endpoint            |
| `/logout`                | GET       | Log out user                  |

## Troubleshooting

### Common Issues

1. **Permission Errors**: Ensure your Facebook app has been approved for all required permissions
2. **Token Issues**: Access tokens may expire; try logging out and back in
3. **Media Upload Failures**: Check file size and format requirements
4. **API Rate Limits**: Facebook imposes limits on API calls; space out your requests

### Debugging

The application includes a debug page at `/debug` that shows:

- Current session information
- API endpoint testing
- Permission status

## Deployment

For production deployment:

1. Set `FLASK_ENV=production` in your environment
2. Use a production WSGI server like Gunicorn:

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

3. Configure a reverse proxy like Nginx
4. Set up SSL certificates for HTTPS
5. Update your Facebook app settings with the production domain

## Security Considerations

- Never commit sensitive information like app secrets to version control
- Use HTTPS in production to protect user data
- Validate all user inputs to prevent injection attacks
- Implement rate limiting to prevent API abuse
- Regularly review Facebook app permissions and access tokens

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## Support

If you encounter issues or have questions:

1. Check the troubleshooting section above
2. Review Facebook's [Graph API documentation](https://developers.facebook.com/docs/graph-api)
3. Create an issue in the GitHub repository

## Acknowledgments

- Facebook for providing the Graph API
- Flask community for the excellent web framework
- Bootstrap for the responsive UI components
