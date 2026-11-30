# Django Learning Projects

Two projects I built while learning Django and Django REST Framework (DRF), mostly by following video courses. They are **learning projects, not production code**: the code is full of my own study comments, there are no tests, and both projects have bugs and design shortcuts I know about. I list them below.

| Folder | What it is | Stack |
|---|---|---|
| [`studybud/`](studybud) | A server-rendered study-room app where users create rooms by topic and chat in them | Django 6, Django templates, SQLite |
| [`drf-products-api/`](drf-products-api) | A small CRUD REST API for a `Product` model, plus Python scripts that call it | Django 6, Django REST Framework, SQLite, `requests` |

Built between December 2025 and May 2026.

---

## 1. StudyBud (Django, server-rendered)

Based on Dennis Ivy's *StudyBud* Django course. There is no API in this project: every view renders an HTML template.

### What it does
- Register, log in and log out with Django's built-in `User` model and session authentication.
- Users create study **rooms**, each with a **topic**. The host can edit or delete their own room.
- Logged-in users post **messages** in a room. Posting a message adds you to the room's participants.
- Users can delete their own messages.
- The home page lists rooms, with a topic filter and a search box (room name, description or topic).
- A "recent activity" panel shows messages from rooms you host or joined.
- A profile page shows a user's rooms, topics and messages.

### What I learned
- The project/app structure, `settings.py`, URL routing with named URLs and `include()`.
- Models and relationships: `ForeignKey` (`on_delete=CASCADE` vs `SET_NULL`), `ManyToManyField` with `related_name`, `auto_now` vs `auto_now_add`, `Meta.ordering`, `__str__`.
- Migrations, the admin site, and the ORM: `filter`, `exclude`, `Q` objects for OR conditions, lookups across relationships (`topic__name__icontains`), reverse relations (`room.message_set`), `.distinct()`, `.count()`.
- Function-based views, `render`/`redirect`, `ModelForm`, `form.save(commit=False)`, and the post/redirect/get pattern.
- Authentication: `authenticate`, `login`, `logout`, `UserCreationForm`, and `@login_required`.
- Template inheritance (`extends`, `block`, `include`), template filters (`timesince`, `length`), `{% empty %}`, the messages framework, and CSRF tokens.
- Why to validate on the server even when the HTML form has `required`.

### Known issues and limitations
I tested these myself; they are real bugs, not guesses.
- **Duplicate messages in "recent activity".** The query joins room participants without `.distinct()`, so one message appears once for every participant in a room you host.
- **Login is case-sensitive but registration is not.** Registration lowercases the username and login doesn't, so registering as `Mixed` and logging in as `Mixed` fails.
- **Missing objects return 500 errors.** `update-room`, `delete-room`, `delete-message` and `user` use `.get()`. Missing IDs should return 404 with `get_object_or_404`.
- **URLs use `<str:pk>`**, so `/room/abc/` crashes with a `ValueError`. It should be `<int:pk>`.
- **Wrong status codes.** "Room not found" and "You are not allowed here" both come back as **200**; they should be 404 and 403.
- **Deleting a user who hosts rooms breaks the home page.** `host` is `SET_NULL`, so the template's link to the host's profile raises `NoReverseMatch`.
- **Create-room loses form errors.** After an invalid submit, the view renders a new empty form.
- **Message "delete" is a soft delete done by overwriting the body** with a fixed string, and templates compare against that string. A boolean `is_deleted` field would be cleaner. The rule that blocks deleting an edited message has no real edit feature behind it.
- **Message ordering.** Messages are sorted by `-updated`, so the room chat shows newest first, and a deleted message jumps to the top.
- **Only an admin can create topics.** Users can only pick existing topics, and topic names aren't unique.
- **Logout is a GET request**, which isn't best practice.
- **No pagination and possible N+1 queries.** Room messages aren't paginated, and templates load related users and rooms without `select_related`.
- **Not production-ready:** CSS is inline in the templates, there are no static files, no tests and SQLite only. `DEBUG` defaults to on.

---

## 2. Products REST API (Django REST Framework)

Based on the CodingEntrepreneurs DRF course (`cfehome` is the course's project name). It's a step-by-step walk through the different ways to write the same endpoints in DRF.

### What it does
- A `Product` model (`title`, `content`, `price`) with a computed `sale_price` property.
- The same CRUD operations written several ways:
  - a plain Django `JsonResponse` view
  - `@api_view` function views
  - generic class-based views (`RetrieveAPIView`, `CreateAPIView`, `ListAPIView`, `ListCreateAPIView`, `UpdateAPIView`, `DestroyAPIView`)
  - one view built from mixins that handles list, detail, create, update and delete
- Session and token authentication (`rest_framework.authtoken`, `/api/auth/`), with `IsAuthenticated` as the global default.
- A custom permission, `IsStaffPermission`. It extends `DjangoModelPermissions` to require staff status and to require the `view` permission for GET requests. A mixin applies it to the class-based views.
- `py_client/`: small `requests` scripts that call each endpoint, including one that gets a token and sends it in the `Authorization` header.

### Endpoints
| URL | View style |
|---|---|
| `POST /api/auth/` | Token login (`obtain_auth_token`) |
| `GET /api/` , `/api/test/` | Plain Django views (JSON echo and listing) |
| `GET /api/drf_get/` , `POST /api/drf_post/` | `@api_view` |
| `/api/products/<id>/`, `create/`, `list/`, `list_create/`, `update/<id>/`, `delete/<id>/` | Generic class-based views (staff + model permissions) |
| `/api/products/mixin/`, `mixin/<id>/` | One view built from mixins |
| `/api/products/alt_view/`, `alt_view/<id>/` | One `@api_view` function handling list, detail and create |

### What I learned
- Serializing with `model_to_dict`, `.values()` and `ModelSerializer`, and why serializers are the better option.
- `serializer.is_valid()`, `.save()` and `validated_data`, and changing what gets saved in `perform_create`.
- `SerializerMethodField` vs a model `@property`. Rule of thumb: model logic goes on the model, presentation logic goes in the serializer.
- How generic views are built from mixins plus `GenericAPIView`, and how method resolution order (MRO) decides which mixin method runs.
- The difference between authentication and permissions, and how DRF combines several permission classes (all must pass).
- How `DjangoModelPermissions` maps HTTP methods to `add`/`change`/`delete`/`view` permissions, and how to override `perms_map`.
- Why an unauthenticated request gets 403 rather than 401 when `SessionAuthentication` is the first authentication class.
- Calling and testing an API from Python with `requests` (JSON bodies, query params, headers, tokens).

### Known issues and limitations
- **Inconsistent permissions.** The class-based product views require staff status and model permissions. `alt_view` and `drf_post` only use the global `IsAuthenticated` default, so any logged-in non-staff user can create products through them. I tested this.
- **The plain Django views (`/api/`, `/api/test/`) aren't DRF views**, so the DRF permissions don't apply to them. `/api/` returns all products to anonymous users, and `/api/test/` raises a 500 on an invalid JSON body.
- **Wrong status codes.** Validation errors in `drf_post` and `alt_view` come back with **200** instead of 400, and creates there return 200 instead of 201.
- **The mixin view only works when an `<id>` is given.** A `PUT` or `DELETE` on `/api/products/mixin/` without an ID raises an `AssertionError` (500). There is no `PATCH` handler.
- **Two URLs in `api/urls.py` share the name `api-home`.**
- **Money is handled as a float.** `sale_price` converts the `Decimal` price to `float` and returns a string; `get_discount()` returns a hard-coded `"122"`.
- **No pagination, no custom serializer validation, no tests.** Tokens never expire. `order_by("?")` is used for random ordering, which is slow on large tables.
- **The `py_client` scripts have hard-coded IDs** (for example `delete/33/`) and assume a local server with matching data.
- **Some long code comments are study notes and are out of date or wrong.** One says unauthenticated requests get 401; with this configuration they get 403.

---

## Running them locally

Each project is independent. From the project folder:

```bash
python -m venv venv
venv\Scripts\activate          # Windows  (macOS/Linux: source venv/bin/activate)
pip install -r requirements.txt
cd backend                     # only for drf-products-api
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Both `settings.py` files read `DJANGO_SECRET_KEY` and `DJANGO_DEBUG` from the environment (see `.env.example`). Without them, a dev-only key is used and `DEBUG` is on. That's fine for running locally and **not suitable for deployment**.

For StudyBud, create a few topics in `/admin/` first, because users can't create topics from the site.

## What I'd do differently next time
- Write tests from the start.
- Use `get_object_or_404` and the correct HTTP status codes everywhere.
- Set permissions in one place.
- Use a custom user model, PostgreSQL and real configuration management.
- Move study notes into a separate notes file and keep code comments short.
