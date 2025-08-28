from fastapi import FastAPI
from app.routers.admin_mock_test import router as admin_mock_test_router
from app.routers.tests import router as tests_router

app = FastAPI()
app.include_router(admin_mock_test_router)
app.include_router(tests_router)
