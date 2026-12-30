# Snippet export / import

This document describes the API contract and file format for exporting and importing snippets
([#235](https://github.com/snypy/snypy-backend/issues/235),
[#124](https://github.com/snypy/snypy-backend/issues/124)).

Files:

- [`export-import/export.schema.json`](export-import/export.schema.json): JSON Schema (draft 2020-12) of the export file, version 1
- [`export-import/examples/export.json`](export-import/examples/export.json): example export, also a valid import body
- [`export-import/examples/export-empty.json`](export-import/examples/export-empty.json): export of an empty result
- [`export-import/examples/import-response-201.json`](export-import/examples/import-response-201.json): import success response
- [`export-import/examples/import-response-400.json`](export-import/examples/import-response-400.json): validation error response
- [`export-import/examples/import-response-400-language.json`](export-import/examples/import-response-400-language.json): unknown language response
- [`export-import/examples/import-response-400-version.json`](export-import/examples/import-response-400-version.json): unsupported version response

## Goals

- Export the snippets matching the current snippet-list filter, with their files and labels, as one JSON file.
- Import such a file into the personal scope or into a team, on the same or another SnyPy instance.
- Every imported snippet and new label belongs to the importing user.

## File format (version 1)

```json
{
  "format": "snypy-export",
  "version": 1,
  "snippets": [
    {
      "title": "Read-only DRF viewset",
      "description": "",
      "visibility": "PUBLIC",
      "created_date": "2026-09-27T16:00:00Z",
      "modified_date": "2026-09-27T16:00:00Z",
      "labels": ["django"],
      "files": [{ "name": "viewsets.py", "language": "python", "description": "", "content": "..." }]
    }
  ]
}
```

| Field | Type | Required on import | Maps to / rule |
| --- | --- | --- | --- |
| `format` | string | yes | Always `"snypy-export"` |
| `version` | integer | yes | `1` |
| `snippets[]` | array | yes (may be empty) | |
| `snippets[].title` | string, 1-255 chars | yes | `Snippet.title` |
| `snippets[].description` | string | no, default `""` | `Snippet.description` |
| `snippets[].visibility` | `"PUBLIC"` \| `"PRIVATE"` | no, default `"PRIVATE"` | `Snippet.visibility` |
| `snippets[].created_date`, `modified_date` | string (RFC 3339) | no | Informational, ignored on import |
| `snippets[].labels[]` | array of strings, 1-255 chars | no, default `[]` | `Label.name` |
| `snippets[].files[]` | array | no, default `[]` | `File` rows of the snippet |
| `files[].name` | string, 1-255 chars | yes | `File.name` |
| `files[].language` | string, 1-255 chars | yes | `Language.name` |
| `files[].description` | string (Markdown) | no, default `""` | `File.description` |
| `files[].content` | string | no, default `""` | `File.content` |

The file contains no database, user or team ids. Labels and languages are referenced by name.
Unknown properties are ignored on import, so later minor additions do not break older importers;
incompatible changes bump `version`.

Not exported: ids, user and team identities, favorites (per-user state) and `Extension` rows
(instance-level reference data).

## Endpoints

Both endpoints are extra actions on `SnippetViewSet`, use the existing authentication (token or
session) and are part of the OpenAPI schema.

### `GET /api/v1/snippet/export/`

Requires the `snippets.view_snippet` permission. Accepts the same query parameters as
`GET /api/v1/snippet/` (`search`, `labels`, `visibility`, `files__language`, `user`, `team`,
`team_is_null`, `favorite`, `labeled`). The result is not paginated.

The export contains every snippet the user can see that matches the filter. That includes public
snippets of other users; use `user` to export only your own.

Response `200 OK` with `Content-Disposition: attachment; filename="snypy-export-<YYYY-MM-DD>.json"`.
An empty result is still `200`, with an empty `snippets` array.

### `POST /api/v1/snippet/import/`

Requires the `snippets.add_snippet` and `snippets.add_label` permissions. The body is the export
file as `application/json`. To import into a team, add the team id to the document:

```json
{ "format": "snypy-export", "version": 1, "team": 3, "snippets": [] }
```

Without `team` (or with `null`) the snippets are imported into the personal scope.

| Status | When |
| --- | --- |
| `201` | Import committed (also for an empty file; counts are `0`) |
| `400` | Not JSON, validation error, unsupported `format`/`version`, invalid or not permitted `team`, unknown language without permission to add it |
| `401` | Not authenticated |
| `403` | Missing `snippets.add_snippet` or `snippets.add_label` permission |

Validation errors use the field-keyed format of the rest of the API. Errors in `snippets` are keyed
by the index of the failing snippet.

## Import rules

- **Transaction.** All rows are created in one transaction. If anything fails, nothing is imported.
- **Ownership.** Imported snippets and new labels get the importing user as `user`.
- **Teams.** Only a `CONTRIBUTOR` or `EDITOR` of the team can import into it, the same rule as for
  creating a team snippet.
- **Labels.** A label with the same name (exact match) in the target scope is reused, otherwise it is
  created. The scope is the team's labels for a team import and the user's own labels without a team
  for a personal import.
- **Languages.** `Language.name` is matched exactly. A missing language is created if the user has the
  `snippets.add_language` permission. Otherwise the import is rejected and the response lists the
  missing languages, because languages are shared by the whole instance.

## Edge cases

| Case | Behaviour |
| --- | --- |
| Same file imported twice | Snippets are created again (no duplicate detection). Labels are reused by name |
| Same label twice in one snippet | Applied once |
| Duplicate file names within one snippet | Allowed |
| Snippet without files | Allowed |
| Team snippets on export | Exported without their team; the import target is chosen per request |

An import can contain up to 1000 snippets and 10000 files, with up to 500 files and 100 labels per snippet. Split larger files. A reverse proxy in front of the API may limit the size
of the request body.
