class ApiNoStoreMiddleware:
    """
    Tells browsers and proxies not to keep copies of API answers, which can
    hold private snippets and account data.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        if request.path.startswith("/api/") and not response.has_header("Cache-Control"):
            response["Cache-Control"] = "no-store"

        return response
