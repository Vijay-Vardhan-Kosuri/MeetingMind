from django.http import Http404

from apps.core.exceptions import custom_exception_handler


def test_custom_exception_handler_formats_404():
    resp = custom_exception_handler(Http404(), {})
    assert resp.status_code == 404
    assert resp.data["error"]["code"] == "not_found"
