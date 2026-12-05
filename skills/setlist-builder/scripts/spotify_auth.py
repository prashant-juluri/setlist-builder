"""Shared Spotify sign-in for the Setlist Builder scripts.

Uses the Authorization Code flow with PKCE, so only a Client ID is needed:
no client secret is ever read, stored or sent.

Client ID lookup order: --client-id flag, then SPOTIFY_CLIENT_ID, then
SPOTIPY_CLIENT_ID. The redirect URI defaults to http://127.0.0.1:8888/callback
(add exactly this URI to your app at developer.spotify.com/dashboard), or set
SPOTIFY_REDIRECT_URI.

The access token is cached at ~/.cache/setlist-builder/token so you sign in
once. Delete that file to sign out.
"""
import os
import sys

DEFAULT_REDIRECT = "http://127.0.0.1:8888/callback"
CACHE_PATH = os.path.join(os.path.expanduser("~"), ".cache", "setlist-builder", "token")


def add_auth_args(parser):
    parser.add_argument("--client-id", help="Spotify app Client ID (or set SPOTIFY_CLIENT_ID)")


def get_client(scope, client_id=None):
    try:
        import spotipy
        from spotipy.oauth2 import SpotifyPKCE
    except ImportError:
        sys.exit("spotipy is not installed. Run:  pip install spotipy==2.26.0")

    client_id = client_id or os.environ.get("SPOTIFY_CLIENT_ID") or os.environ.get("SPOTIPY_CLIENT_ID")
    if not client_id:
        sys.exit(
            "No Spotify Client ID. Create an app at https://developer.spotify.com/dashboard "
            f"(redirect URI {DEFAULT_REDIRECT}, Web API ticked), then pass --client-id "
            "or set SPOTIFY_CLIENT_ID."
        )
    redirect = os.environ.get("SPOTIFY_REDIRECT_URI") or os.environ.get("SPOTIPY_REDIRECT_URI") or DEFAULT_REDIRECT
    os.makedirs(os.path.dirname(CACHE_PATH), exist_ok=True)
    auth = SpotifyPKCE(client_id=client_id, redirect_uri=redirect, scope=scope,
                       cache_path=CACHE_PATH, open_browser=True)
    return spotipy.Spotify(auth_manager=auth, retries=3, status_retries=3, backoff_factor=0.5)
