import re

import pytest
from django.urls import reverse


@pytest.mark.browser
def test_form_preview_layouts_addons_and_errors(preview_server: str) -> None:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": 390, "height": 844})
        try:
            response = page.goto(f"{preview_server}{reverse('form_preview')}")
            assert response is not None and response.ok

            email_label = page.locator('label[for="id_email"]')
            email = page.locator("#id_email")
            assert email.get_attribute("hx-post") == "/validate/email/"
            assert email.get_attribute("hx-trigger") == "blur changed"
            assert email.get_attribute("data-component") == "adapter"
            assert '"/validate/email/"' in page.locator("pre").inner_text()
            email_class = email.get_attribute("class")
            assert email_class is not None and "input-sm" in email_class.split()
            email_group = page.locator(".md\\:col-span-2")
            assert email_group.count() == 1
            company_box = page.locator('label[for="id_company"]').bounding_box()
            role_box = page.locator('label[for="id_role"]').bounding_box()
            assert company_box is not None and role_box is not None
            assert company_box["y"] < role_box["y"]
            assert not page.evaluate(
                "document.documentElement.scrollWidth > "
                "document.documentElement.clientWidth"
            )

            label_box = email_label.bounding_box()
            input_box = email.bounding_box()
            assert label_box is not None and input_box is not None
            assert label_box["y"] < input_box["y"]

            inline_choices = page.locator("#id_plan")
            assert (
                inline_choices.evaluate(
                    "element => getComputedStyle(element).flexDirection"
                )
                == "row"
            )
            assert (
                inline_choices.evaluate("element => getComputedStyle(element).flexWrap")
                == "wrap"
            )
            checkbox_choices = page.locator("#id_features")
            assert (
                checkbox_choices.evaluate(
                    "element => getComputedStyle(element).flexDirection"
                )
                == "row"
            )

            price = page.locator("#id_price")
            addon_group = price.locator("xpath=..")
            addon_group_class = addon_group.get_attribute("class")
            assert addon_group_class is not None
            assert "join" in addon_group_class.split()
            assert addon_group.locator("span").all_text_contents() == ["$", "USD"]
            price_class = price.get_attribute("class")
            assert price_class is not None
            assert "join-item" in price_class.split()

            tier_legend_box = page.locator(
                '[data-testid="horizontal-choices"] legend'
            ).bounding_box()
            tier_choices_box = page.locator("#id_tier").bounding_box()
            assert tier_legend_box is not None and tier_choices_box is not None
            assert (
                tier_choices_box["y"]
                >= tier_legend_box["y"] + tier_legend_box["height"]
            )

            page.set_viewport_size({"width": 1280, "height": 900})
            label_box = email_label.bounding_box()
            input_box = email.bounding_box()
            assert label_box is not None and input_box is not None
            horizontal_group = email_label.locator("xpath=..")
            assert (
                horizontal_group.evaluate(
                    "element => getComputedStyle(element).display"
                )
                == "flex"
            )
            assert (
                horizontal_group.evaluate(
                    "element => getComputedStyle(element).flexDirection"
                )
                == "row"
            )
            assert input_box["x"] > label_box["x"]
            company_box = page.locator('label[for="id_company"]').bounding_box()
            role_box = page.locator('label[for="id_role"]').bounding_box()
            assert company_box is not None and role_box is not None
            assert company_box["x"] < role_box["x"]
            assert abs(company_box["y"] - role_box["y"]) < 2
            email_group_box = email_group.bounding_box()
            assert email_group_box is not None
            assert email_group_box["width"] > company_box["width"] * 1.5
            tier_legend = page.locator('[data-testid="horizontal-choices"] legend')
            tier_choices = page.locator("#id_tier")
            legend_box = tier_legend.bounding_box()
            choices_box = tier_choices.bounding_box()
            assert legend_box is not None and choices_box is not None
            assert choices_box["x"] >= legend_box["x"] + legend_box["width"]
            assert choices_box["y"] < legend_box["y"] + legend_box["height"]
            assert not page.evaluate(
                "document.documentElement.scrollWidth > "
                "document.documentElement.clientWidth"
            )

            page.locator("form").evaluate("form => form.noValidate = true")
            page.get_by_role("button", name="Validate fields").click()
            email = page.locator("#id_email")
            assert email.get_attribute("aria-invalid") == "true"
            describedby = email.get_attribute("aria-describedby")
            assert describedby is not None
            assert re.search(r"id_email_error", describedby)
            assert page.locator("#id_email_error").is_visible()
        finally:
            browser.close()
