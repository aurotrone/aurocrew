"""Path and URL checks shared by the Aurocrew packages.

``safe_requests`` and ``ssrf_adapter`` need ``requests``, which aurocrew-core does
not install: a package that fetches through them declares it.
"""
