"""Selenium tests for the Task Manager app."""
import os
import uuid

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

BASE_URL = os.environ.get("APP_URL", "http://localhost:5000")


@pytest.fixture
def driver():
    opts = Options()
    for arg in ("--headless=new", "--no-sandbox", "--disable-dev-shm-usage"):
        opts.add_argument(arg)
    drv = webdriver.Chrome(options=opts)
    drv.implicitly_wait(5)
    yield drv
    drv.quit()


def add_task(driver, title):
    driver.get(BASE_URL)
    driver.find_element(By.ID, "title").send_keys(title)
    driver.find_element(By.ID, "add-btn").click()


def task_titles(driver):
    return [e.text for e in driver.find_elements(By.CLASS_NAME, "task-title")]


def test_homepage_loads(driver):
    driver.get(BASE_URL)
    assert driver.title == "Task Manager"
    assert driver.find_element(By.ID, "heading").text == "Task Manager"


def test_add_task(driver):
    title = f"Task {uuid.uuid4().hex[:6]}"
    add_task(driver, title)
    assert title in task_titles(driver)


def test_delete_task(driver):
    title = f"Delete {uuid.uuid4().hex[:6]}"
    add_task(driver, title)
    item = [li for li in driver.find_elements(By.CLASS_NAME, "task")
            if title in li.text][0]
    item.find_element(By.CLASS_NAME, "delete-btn").click()
    assert title not in task_titles(driver)
