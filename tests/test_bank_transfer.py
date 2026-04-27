import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time


class TestBankTransfer:
    
    def test_card_number_validation_fail(self, driver):
        """
        ДЕФЕКТ №1: Номер карты может содержать более 16 цифр
        """
        wait = WebDriverWait(driver, 20)
        
        rub_account = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//h2[text()='Рубли']"))
        )
        rub_account.click()
        
        card_input = wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "input[placeholder='0000 0000 0000 0000']"))
        )
        card_input.send_keys("1111 2222 3333 4444 5")
        
        amount_inputs = driver.find_elements(By.CSS_SELECTOR, "input[type='text']")
        amount_input = amount_inputs[1]
        amount_input.clear()
        amount_input.send_keys("500")
        
        transfer_button = wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "button.g-button"))
        )
        transfer_button.click()
        
        alert = wait.until(EC.alert_is_present())
        alert_text = alert.text
        alert.accept()
        
        pytest.fail(
            f"БАГ: Номер карты из 17 цифр принят!\nAlert: {alert_text}"
        )
    
    def test_negative_amount_transfer_fail(self, driver):
        """
        ДЕФЕКТ №2: Поле суммы принимает отрицательные значения
        """
        wait = WebDriverWait(driver, 20)
        
        rub_account = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//h2[text()='Рубли']"))
        )
        rub_account.click()
        
        card_input = wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "input[placeholder='0000 0000 0000 0000']"))
        )
        card_input.send_keys("1111 2222 3333 4444")
        
        amount_inputs = driver.find_elements(By.CSS_SELECTOR, "input[type='text']")
        amount_input = amount_inputs[1]
        amount_input.clear()
        amount_input.send_keys("-100")
        
        transfer_button = wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "button.g-button"))
        )
        transfer_button.click()
        
        alert = wait.until(EC.alert_is_present())
        alert_text = alert.text
        alert.accept()
        
        pytest.fail(
            f"БАГ: Отрицательная сумма -100 принята!\nAlert: {alert_text}"
        )
    
    def test_card_number_not_reset_on_account_switch(self, driver):
        """
        ДЕФЕКТ №3: При переключении между счетами номер карты не сбрасывается
        """
        wait = WebDriverWait(driver, 20)
        
        rub_account = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//h2[text()='Рубли']"))
        )
        rub_account.click()
        
        card_input = wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "input[placeholder='0000 0000 0000 0000']"))
        )
        card_input.send_keys("1111 2222 3333 4444")
        card_value_before = card_input.get_attribute("value")
        
        usd_account = driver.find_element(By.XPATH, "//h2[text()='Доллары']")
        usd_account.click()
        
        time.sleep(1)
        
        card_value_after = card_input.get_attribute("value")
        
        if card_value_after == card_value_before and card_value_after != "":
            pytest.fail(
                f"БАГ: Номер карты не сбросился при смене счёта!\n"
                f"Было: '{card_value_before}', стало: '{card_value_after}'"
            )
    
    def test_balance_not_updated_after_transfer(self, driver):
        """
        ДЕФЕКТ №4: Баланс счёта не обновляется после перевода
        """
        wait = WebDriverWait(driver, 20)
        
        rub_account = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//h2[text()='Рубли']"))
        )
        rub_account.click()
        
        balance_element = wait.until(
            EC.presence_of_element_located((By.ID, "rub-sum"))
        )
        balance_before = int(balance_element.text.replace("'", "").replace(" ", ""))
        
        card_input = wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "input[placeholder='0000 0000 0000 0000']"))
        )
        card_input.send_keys("1111 2222 3333 4444")
        
        amount_inputs = driver.find_elements(By.CSS_SELECTOR, "input[type='text']")
        amount_input = amount_inputs[1]
        amount_input.clear()
        amount_input.send_keys("500")
        
        transfer_amount = 500
        commission = transfer_amount // 10
        expected_balance = balance_before - (transfer_amount + commission)
        
        transfer_button = wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "button.g-button"))
        )
        transfer_button.click()
        
        alert = wait.until(EC.alert_is_present())
        alert.accept()
        
        time.sleep(1)
        
        balance_after = int(balance_element.text.replace("'", "").replace(" ", ""))
        
        if balance_after == balance_before:
            pytest.fail(
                f"БАГ: Баланс не обновился после перевода!\n"
                f"Баланс до: {balance_before}\n"
                f"Баланс после: {balance_after}\n"
                f"Ожидалось: {expected_balance}"
            )
        
        if balance_after != expected_balance:
            pytest.fail(
                f"БАГ: Баланс обновился некорректно!\n"
                f"Баланс до: {balance_before}\n"
                f"Баланс после: {balance_after}\n"
                f"Ожидалось: {expected_balance}"
            )
    
    def test_zero_amount_transfer(self, driver):
        """
        ДЕФЕКТ №5: Перевод нулевой суммы возможен
        """
        wait = WebDriverWait(driver, 20)
        
        rub_account = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//h2[text()='Рубли']"))
        )
        rub_account.click()
        
        card_input = wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "input[placeholder='0000 0000 0000 0000']"))
        )
        card_input.send_keys("1111 2222 3333 4444")
        
        amount_inputs = driver.find_elements(By.CSS_SELECTOR, "input[type='text']")
        amount_input = amount_inputs[1]
        amount_input.clear()
        amount_input.send_keys("0")
        
        transfer_button = wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "button.g-button"))
        )
        transfer_button.click()
        
        alert = wait.until(EC.alert_is_present())
        alert_text = alert.text
        alert.accept()
        
        pytest.fail(
            f"БАГ: Перевод нулевой суммы принят!\nAlert: {alert_text}"
        )