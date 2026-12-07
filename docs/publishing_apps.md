# Publishing apps

You can build your own apps on top of DSMS, for example a dashboard that shows and edits the data of your knowledge items, and publish them for the other users of a DSMS instance.

:::{note}
This is a short, preliminary guide. The DSMS app store is in a pilot phase: some steps are still done by hand by the DSMS team, and details such as the manifest format may change.
:::

## Kinds of apps

- Console: a web app that runs permanently, for example a [Dash](https://dash.plotly.com/) dashboard. Users open it in the browser after signing in to DSMS.
- Workflow: a job that starts, runs and exits, for example a data integration.
- Service: a backend that only the other parts of the same app can reach.

An app can combine several of them, for example a console with its own backend.

## What an app needs

1. A Git repository, one per app. An app with several parts can be one repository with a folder per part. The DSMS team gives you a repository in the GitLab group for DSMS apps.
2. A `Dockerfile`. The container runs as a non-root user. A console or service listens on one port, and a console answers health checks on a path such as `/healthz` without contacting DSMS.
3. A CI pipeline that builds the image into the repository's container registry for every Git tag, with the Git tag as the image tag. Use fixed versions, not `latest`.
4. A manifest `dsms-app.yaml` in the root of the repository that describes the app and its parts for the app store.

A manifest for a console looks like this:

```yaml
manifest: 1
slug: my-dashboard
name: My dashboard
description: Shows the measurements of a knowledge item.

components:
  - name: web
    kind: console
    container:
      image: <registry>/<group>/my-dashboard:1.0.0
    port: 8050
    health_path: /healthz
```

## Consoles: sign-in and access to DSMS

- DSMS puts its login in front of every console, so only signed-in users reach it.
- Every request to the console carries the signed-in user in the header `X-Forwarded-User` and their access token in the header `X-Forwarded-Access-Token`. The environment variable `DSMS_HOST_URL` holds the address of the DSMS instance.
- Use the [DSMS Python SDK](https://dsms-python-sdk.readthedocs.io/en/latest/) with that token, with one client per user. When a newer token arrives for the same user, pass it to the client with `set_token`.
- Never take a token from the URL, the environment or the image, and never use admin or service account credentials. The app acts with the rights of the signed-in user, nothing more.

A minimal example for a Dash or Flask app:

```python
import os
import threading

from flask import request

from dsms import DSMS

_clients = {}
_lock = threading.Lock()


def dsms_client() -> DSMS:
    """The DSMS client of the user who sent the current request."""
    user = request.headers["X-Forwarded-User"]
    token = request.headers["X-Forwarded-Access-Token"]
    with _lock:
        client = _clients.get(user)
        if client is None:
            client = DSMS(host_url=os.environ["DSMS_HOST_URL"], token=token)
            _clients[user] = client
        else:
            client.set_token(token)
    return client
```

:::{note}
One client per user in the same process needs the SDK with one session per client ([pull request #80](https://github.com/MI-FraunhoferIWM/dsms-python-sdk/pull/80)). Until it is released, install the SDK from the branch `fix/per-client-session`:

```bash
pip install "dsms-sdk @ git+https://github.com/MI-FraunhoferIWM/dsms-python-sdk@fix/per-client-session"
```

:::

## Publishing

For now, ask the DSMS team to deploy a tagged version of your app. The app store will take over this step.

## Example

The chemical composition registration app is the first app published this way: a Dash console with a `Dockerfile`, a CI pipeline, a `dsms-app.yaml` and sign-in through DSMS. Ask the DSMS team for access to its repository.
