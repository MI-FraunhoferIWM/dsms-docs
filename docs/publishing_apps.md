# Publishing apps

You can publish your own web apps in DSMS, for example a dashboard that shows the data of your knowledge items. Published apps run on the DSMS servers, behind the DSMS login, and users open them from a knowledge item of type `app`.

:::{note}
This is a short, preliminary guide. Publishing is in a pilot phase: for now, ask the DSMS team to publish your app.
:::

## What your app must do

1. Be a container image with a fixed version, such as `ghcr.io/acme/my-dashboard:1.0.0` (not `latest`), in a registry we can pull from. The registry can be private.
2. Listen on one port, as a non-root user.
3. Serve all its pages and files under the path in the environment variable `DSMS_APP_BASE_PATH`, for example `/store/nash/my-dashboard/`. Most web frameworks have one setting for this:

   | Framework | Setting                                                                 |
   | --------- | ----------------------------------------------------------------------- |
   | Dash      | `Dash(__name__, url_base_pathname=os.environ["DSMS_APP_BASE_PATH"])`    |
   | Streamlit | `streamlit run app.py --server.baseUrlPath "$DSMS_APP_BASE_PATH"`       |
   | Flask     | register your routes under the path, e.g. with a blueprint `url_prefix` |

4. Only if your app reads or writes DSMS data: use the access token of the signed-in user, which comes with every request, with the [DSMS Python SDK](https://dsms-python-sdk.readthedocs.io/en/latest/), and keep one SDK client per user (see the example below). Never use other credentials, and never store the token.

That is all. DSMS takes care of the login, the web address and the HTTPS certificate.

## What your app gets

| What                              | Where                                     |
| --------------------------------- | ----------------------------------------- |
| The path your app is served under | environment variable `DSMS_APP_BASE_PATH` |
| The address of the DSMS instance  | environment variable `DSMS_HOST_URL`      |
| The signed-in user                | request header `X-Forwarded-User`         |
| The user's access token for DSMS  | request header `X-Forwarded-Access-Token` |

Only users who may see the app's knowledge item can open the app. Other users get the DSMS "not found" page, as for an app that does not exist. Your app acts with the rights of the signed-in user, so it can only see and change what that user may see and change in DSMS.

## Example

A complete Dash app that lists knowledge items of the signed-in user:

```python
import os
import threading

import flask
from dash import Dash, Input, Output, dcc, html
from dsms import DSMS

app = Dash(__name__, url_base_pathname=os.environ.get("DSMS_APP_BASE_PATH", "/"))
server = app.server  # for gunicorn

_clients = {}
_lock = threading.Lock()


def dsms_client() -> DSMS:
    """The DSMS client of the user who sent the current request."""
    user = flask.request.headers["X-Forwarded-User"]
    token = flask.request.headers["X-Forwarded-Access-Token"]
    with _lock:
        client = _clients.get(user)
        if client is None:
            client = DSMS(host_url=os.environ["DSMS_HOST_URL"], token=token)
            _clients[user] = client
        else:
            client.set_token(token)
    return client


app.layout = html.Div(
    [
        html.H1("My dashboard"),
        dcc.Interval(id="start", interval=1, max_intervals=1),
        html.Ul(id="items"),
    ]
)


@app.callback(Output("items", "children"), Input("start", "n_intervals"))
def show_items(_):
    hits = dsms_client().search(limit=5)
    return [html.Li(hit.kitem.name) for hit in hits]
```

And its `Dockerfile`:

```dockerfile
FROM python:3.12-slim
RUN pip install --no-cache-dir dash==4.5.0 gunicorn==23.0.0 \
    https://github.com/MI-FraunhoferIWM/dsms-python-sdk/archive/refs/heads/fix/per-client-session.tar.gz
COPY app.py /app/app.py
WORKDIR /app
USER 10001
EXPOSE 8050
CMD ["gunicorn", "--bind", "0.0.0.0:8050", "--threads", "8", "app:server"]
```

:::{note}
One SDK client per user in the same process needs the SDK with one session per client ([pull request #80](https://github.com/MI-FraunhoferIWM/dsms-python-sdk/pull/80)). Until it is released, install the SDK from the branch `fix/per-client-session`, as in the `Dockerfile` above.
:::

To try the app locally, set `DSMS_HOST_URL` and send the two headers yourself, with a token copied from the DSMS web interface.

## Good to know

- Health check: if your app answers a path such as `/healthz` without contacting DSMS, tell us. Otherwise we only check that the port is open.
- Signing in and out: users sign in and out in DSMS, not in your app. Don't add a "Log out" button, it would not sign the user out of DSMS; a link back to DSMS (`DSMS_HOST_URL`) is fine.
- Pages that stay open: after a user signs out of DSMS, the requests of an open page no longer reach your app, they are sent to the sign-in. If your page updates itself with requests in the background, as Dash does, reload the page when such a request is redirected or refused, so that the user sees the sign-in. Ask us for a ready-made script for Dash.
- Cookies: apps share one web address, so if your app sets cookies, give them a name of their own and limit them to `DSMS_APP_BASE_PATH`.
- New versions: build and push a new image with a new version, and ask us to switch to it.

## Publishing

For now, send the DSMS team:

- the image, such as `ghcr.io/acme/my-dashboard:1.0.0`, and its port,
- for a private image: we will tell you how to give us read access, never send a password by email,
- the knowledge item of type `app` the app belongs to.

Later you will publish apps yourself from the `app` knowledge item in DSMS.
