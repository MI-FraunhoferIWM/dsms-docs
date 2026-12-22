# Publishing apps

You can publish your own web apps in DSMS, for example a dashboard that shows the data of your knowledge items. Users open them with "Open app" on a knowledge item of type `app`. An app can run in two places:

- On your own server: you publish it yourself, see [Apps on your own server](#apps-on-your-own-server).
- On the DSMS servers, behind the DSMS login: DSMS runs your app from a container image, see below.

:::{note}
Apps on the DSMS servers are in a pilot phase: for now, ask the DSMS team to publish your app.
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

Later you will publish these apps yourself from the `app` knowledge item in DSMS.

## Apps on your own server

If your app already runs on a server of yours, publish it yourself:

1. Open the app's knowledge item of type `app` and turn on edit mode.
2. Click the pencil next to "Open app" and choose "On your own server".
3. Enter the app's address and, optionally, its version and a note for users, e.g. "Needs the VPN". Use an address other users can reach: `localhost` only works on your own computer, so DSMS refuses it.
4. Choose how users sign in, see below, and publish.

Users who may see the knowledge item then get "Open app". You can change the app there at any time, hide it from users, or remove it:

- "Visible to users": turn it off and save to hide the app from users on the knowledge item for a while; everything else stays as it is. Turn it on again to show it.
- "Remove app": the app is taken off the knowledge item. You can publish it again later; DSMS fills in what it was. DSMS shows the link only to those users, but anyone who knows the address can reach your app, so protect it as you need.

:::{tip}
If the app's address is under "External links" on the knowledge item today, publish the app as above and then remove that link. With single sign-on, users only see "Open app" once an admin has registered the app, so keep the external link until then.
:::

(webapp-sign-in-sso)=

### Single sign-on

Users sign in to your app with their DSMS account, and your app can work with their data for them.

1. Publish the app with single sign-on. DSMS informs the admins of your DSMS instance automatically; they register your app at its address and give you a client ID and a client secret. Until then, DSMS shows you that the app waits for an admin, and users can't open it: for them, the app is not available at the moment.
2. Put [oauth2-proxy](https://oauth2-proxy.github.io/oauth2-proxy/) in front of your app:

   | Setting                          | Value                                                        |
   | -------------------------------- | ------------------------------------------------------------ |
   | `--provider`                     | `keycloak-oidc`                                              |
   | `--oidc-issuer-url`              | `<DSMS address>/auth/realms/dsms`                            |
   | `--client-id`, `--client-secret` | From the admin                                               |
   | `--redirect-url`                 | `<your app's address>/oauth2/callback`                       |
   | `--code-challenge-method`        | `S256`                                                       |
   | `--pass-access-token`            | `true`                                                       |
   | `--cookie-refresh`               | Shorter than the token lifetime of your instance, e.g. `25m` |

3. Your app then gets the signed-in user in the header `X-Forwarded-User` and the user's access token in `X-Forwarded-Access-Token`, as an app on the DSMS servers does. Use them as in the [example](#example), with `DSMS_HOST_URL` set to the DSMS address.

Users see a consent screen the first time they sign in to your app.

While your app is hidden from users, single sign-on keeps working, for 30 days by default. Removing the app stops it right away; publishing the app again in that time brings it back. After that, the admins have to register your app again.

oauth2-proxy keeps its own session. When the user signs out of DSMS, your app may still get the old token for a while, and DSMS refuses it. Then send the user to `/oauth2/sign_out?rd=/`: oauth2-proxy ends its session and signs the user in again.

(webapp-sign-in-token)=

### Access token

Users enter their DSMS access token in your app. This is the quickest to set up, as it needs no admin, and you can switch to single sign-on later.

- Show a form for the token, and pass it to the DSMS Python SDK: `DSMS(host_url="<DSMS address>", token=token)`.
- Users copy their token in DSMS on My profile, under Advanced.
- The token stops working after a while. When DSMS refuses it, ask the user for a new one.
- Keep the token only in the user's session. Never store or log it, and serve your app over HTTPS.

DSMS reminds users to enter their token only in apps they trust.

(webapp-sign-in-none)=

### No sign-in

There is nothing to set up. Anyone with the link can use your app, also without a DSMS account, and your app cannot work with data in DSMS for them.

(webapp-sign-in-own-accounts)=

### Own user accounts

Your app manages its own users and passwords; DSMS passes nothing to it. Tell users in the note how to get an account.
