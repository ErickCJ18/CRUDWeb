# Cuentas validas: admin / admin123  ||  usuario / pass1234
# pytest test_crudweb.py -v --html=reporte.html --self-contained-html     <-------- usar esta linea para correr el codigo y obtener el reporte al final

import os
import time
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options

# Ruta al archivo HTML
APP_URL = "file:///C:/Users/JM/Documents/ITLA/C5/P3/CRUD WEB/index.html"

VALID_USER = "admin"
VALID_PASS = "admin123"

@pytest.fixture(scope="function")
def driver():
    opts = Options()
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--window-size=1280,800")
    drv = webdriver.Chrome(options=opts)
    drv.get(APP_URL)
    yield drv
    drv.quit()

def wait(drv, seconds=5):
    return WebDriverWait(drv, seconds)

def screenshot(drv, name):
    "Tira screenshots y las guarda en su debida carpeta"
    os.makedirs("screenshots", exist_ok=True)
    drv.save_screenshot(f"screenshots/{name}.png")


def login(drv, user, password):
    wait(drv).until(EC.visibility_of_element_located((By.ID, "login-user")))
    drv.find_element(By.ID, "login-user").clear()
    drv.find_element(By.ID, "login-user").send_keys(user)
    drv.find_element(By.ID, "login-pass").clear()
    drv.find_element(By.ID, "login-pass").send_keys(password)
    drv.find_element(By.ID, "login-btn").click()


def add_task(drv, name):
    field = wait(drv).until(EC.visibility_of_element_located((By.ID, "actname")))
    field.clear()
    field.send_keys(name)
    drv.find_element(By.ID, "add").click()
    time.sleep(0.4)

# HU-01: LOGIN

class TestHU01Login:
    "Historia de usuario 1 – Inicio de sesión"

    def test_login_happy_path(self, driver):
        login(driver, VALID_USER, VALID_PASS)
        app = wait(driver).until(EC.visibility_of_element_located((By.ID, "app-screen")))
        screenshot(driver, "HU01_login_exitoso")
        assert app.is_displayed(), "La pantalla de la app debería ser visible"

    def test_login_wrong_password(self, driver):
        login(driver, VALID_USER, "wrongpass")
        error = wait(driver).until(EC.visibility_of_element_located((By.ID, "login-error")))
        screenshot(driver, "HU01_login_contrasena_incorrecta")
        assert error.is_displayed(), "Debe mostrarse el mensaje de error"

    def test_login_empty_fields(self, driver):
        login(driver, "", "")
        screenshot(driver, "HU01_login_campos_vacios")
        login_screen = driver.find_element(By.ID, "login-screen")
        assert login_screen.is_displayed(), "Debe permanecer en la pantalla de login"

    def test_login_max_length_user(self, driver):
        long_user = "a" * 255
        login(driver, long_user, VALID_PASS)
        screenshot(driver, "HU01_login_limite_usuario")
        error = driver.find_element(By.ID, "login-error")
        assert error.is_displayed(), "Usuario inexistente de 255 chars debe dar error"

# HU-02: CREAR TAREA (Create)

class TestHU02CrearTarea:
    "Historia de usuario 2 – Crear nueva tarea"

    def test_crear_tarea_happy_path(self, driver):
        login(driver, VALID_USER, VALID_PASS)
        add_task(driver, "Tarea de prueba Selenium")
        screenshot(driver, "HU02_crear_tarea_exitoso")
        items = driver.find_elements(By.CSS_SELECTOR, "#show li")
        assert any("Tarea de prueba Selenium" in li.text for li in items)

    def test_crear_tarea_nombre_vacio(self, driver):
        login(driver, VALID_USER, VALID_PASS)
        driver.find_element(By.ID, "actname").clear()
        driver.find_element(By.ID, "add").click()
        screenshot(driver, "HU02_crear_tarea_vacia")
        # Se espera un alert
        try:
            alert = driver.switch_to.alert
            alerta_text = alert.text
            alert.accept()
            assert "vacía" in alerta_text or "caracteres" in alerta_text
        except Exception:
            pytest.fail("Se esperaba una alerta de validación")

    def test_crear_tarea_nombre_dos_chars(self, driver):
        login(driver, VALID_USER, VALID_PASS)
        add_task_raw(driver, "AB")
        screenshot(driver, "HU02_crear_tarea_limite_inferior")
        try:
            alert = driver.switch_to.alert
            alert.accept()
        except Exception:
            pytest.fail("Debería aparecer alerta para nombre < 3 chars")

    def test_crear_tarea_nombre_tres_chars(self, driver):
        login(driver, VALID_USER, VALID_PASS)
        add_task(driver, "ABC")
        screenshot(driver, "HU02_crear_tarea_limite_minimo")
        items = driver.find_elements(By.CSS_SELECTOR, "#show li")
        assert any("ABC" in li.text for li in items)

    def test_crear_tarea_nombre_100_chars(self, driver):
        login(driver, VALID_USER, VALID_PASS)
        nombre = "T" * 100
        add_task(driver, nombre)
        screenshot(driver, "HU02_crear_tarea_limite_100")
        items = driver.find_elements(By.CSS_SELECTOR, "#show li")
        assert any(nombre[:10] in li.text for li in items)


def add_task_raw(drv, name):
    field = wait(drv).until(EC.visibility_of_element_located((By.ID, "actname")))
    field.clear()
    field.send_keys(name)
    drv.find_element(By.ID, "add").click()
    time.sleep(0.3)

# HU-03: LEER / LISTAR TAREAS (Read)

class TestHU03LeerTareas:
    "Historia de usuario 3 – Ver la lista de tareas"

    def test_leer_tareas_happy_path(self, driver):
        login(driver, VALID_USER, VALID_PASS)
        add_task(driver, "Tarea visible 1")
        add_task(driver, "Tarea visible 2")
        screenshot(driver, "HU03_leer_tareas")
        items = driver.find_elements(By.CSS_SELECTOR, "#show li")
        assert len(items) >= 2

    def test_leer_tareas_lista_vacia(self, driver):
        login(driver, VALID_USER, VALID_PASS)
        screenshot(driver, "HU03_lista_vacia")
        items = driver.find_elements(By.CSS_SELECTOR, "#show li")
        assert len(items) == 0

    def test_filtro_pendientes(self, driver):
        login(driver, VALID_USER, VALID_PASS)
        add_task(driver, "Pendiente A")
        add_task(driver, "Completada B")
        # Marcar la segunda como completada
        checkboxes = driver.find_elements(By.CSS_SELECTOR, "#show li input[type='checkbox']")
        if len(checkboxes) >= 2:
            checkboxes[-1].click()
            time.sleep(0.3)
        # Ciclar filtro hasta "Pendientes"
        ciclar_filtro(driver, "Filtro: Pendientes")
        screenshot(driver, "HU03_filtro_pendientes")
        items = driver.find_elements(By.CSS_SELECTOR, "#show li")
        for item in items:
            assert "✅" not in item.text


def ciclar_filtro(drv, texto_objetivo):
    for _ in range(3):
        btn = drv.find_element(By.ID, "filter")
        if btn.text == texto_objetivo:
            break
        btn.click()
        time.sleep(0.3)

# HU-04: ACTUALIZAR TAREA (Update)

class TestHU04ActualizarTarea:
    "Historia de usuario 4 – Editar una tarea existente"

    def test_editar_tarea_happy_path(self, driver):
        login(driver, VALID_USER, VALID_PASS)
        add_task(driver, "Nombre original")
        label = wait(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, "#show li label")))
        driver.execute_script("arguments[0].dispatchEvent(new MouseEvent('dblclick', {bubbles:true}))", label)
        time.sleep(0.3)
        edit_input = wait(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, "#show li input[type='text']")))
        edit_input.clear()
        edit_input.send_keys("Nombre editado")
        edit_input.send_keys(Keys.ENTER)
        time.sleep(0.4)
        screenshot(driver, "HU04_editar_exitoso")
        items = driver.find_elements(By.CSS_SELECTOR, "#show li")
        assert any("Nombre editado" in li.text for li in items)

    def test_editar_tarea_nombre_vacio(self, driver):
        login(driver, VALID_USER, VALID_PASS)
        add_task(driver, "Tarea a editar")
        label = wait(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, "#show li label")))
        driver.execute_script("arguments[0].dispatchEvent(new MouseEvent('dblclick', {bubbles:true}))", label)
        time.sleep(0.3)
        edit_input = wait(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, "#show li input[type='text']")))
        edit_input.clear()
        edit_input.send_keys(Keys.ENTER)
        screenshot(driver, "HU04_editar_nombre_vacio")
        try:
            alert = driver.switch_to.alert
            alert.accept()
        except Exception:
            pytest.fail("Debería aparecer alerta al dejar el campo vacío")

    def test_marcar_completada(self, driver):
        login(driver, VALID_USER, VALID_PASS)
        add_task(driver, "Marcar como completada")
        cb = wait(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, "#show li input[type='checkbox']")))
        cb.click()
        time.sleep(0.3)
        screenshot(driver, "HU04_marcar_completada")
        label = driver.find_element(By.CSS_SELECTOR, "#show li label")
        assert "✅" in label.text

    def test_marcar_pendiente_de_nuevo(self, driver):
        login(driver, VALID_USER, VALID_PASS)
        add_task(driver, "Volver a pendiente")
        cb = wait(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, "#show li input[type='checkbox']")))
        cb.click()
        time.sleep(0.2)
        cb.click()
        time.sleep(0.2)
        screenshot(driver, "HU04_desmarcar_tarea")
        label = driver.find_element(By.CSS_SELECTOR, "#show li label")
        assert "✅" not in label.text

# HU-05: ELIMINAR TAREA (Delete)

class TestHU05EliminarTarea:
    "Historia de usuario 5 – Eliminar tareas seleccionadas"

    def test_eliminar_tarea_happy_path(self, driver):
        login(driver, VALID_USER, VALID_PASS)
        add_task(driver, "Tarea a eliminar")
        cb = wait(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, "#show li input[type='checkbox']")))
        cb.click()
        time.sleep(0.2)
        driver.find_element(By.ID, "delete").click()
        time.sleep(0.4)
        screenshot(driver, "HU05_eliminar_exitoso")
        items = driver.find_elements(By.CSS_SELECTOR, "#show li")
        assert not any("Tarea a eliminar" in li.text for li in items)

    def test_eliminar_sin_seleccionar(self, driver):
        login(driver, VALID_USER, VALID_PASS)
        add_task(driver, "Tarea intocable")
        count_before = len(driver.find_elements(By.CSS_SELECTOR, "#show li"))
        driver.find_element(By.ID, "delete").click()
        time.sleep(0.3)
        screenshot(driver, "HU05_eliminar_sin_seleccion")
        count_after = len(driver.find_elements(By.CSS_SELECTOR, "#show li"))
        assert count_before == count_after

    def test_eliminar_multiples(self, driver):
        login(driver, VALID_USER, VALID_PASS)
        add_task(driver, "Eliminar A")
        add_task(driver, "Eliminar B")
        add_task(driver, "Conservar C")
        checkboxes = driver.find_elements(By.CSS_SELECTOR, "#show li input[type='checkbox']")
        # Marcar las dos primeras
        checkboxes[0].click()
        time.sleep(0.1)
        checkboxes[1].click()
        time.sleep(0.1)
        driver.find_element(By.ID, "delete").click()
        time.sleep(0.4)
        screenshot(driver, "HU05_eliminar_multiples")
        items = driver.find_elements(By.CSS_SELECTOR, "#show li")
        assert len(items) == 1
        assert "Conservar C" in items[0].text

# HU-06: CONTADOR DE TAREAS PENDIENTES

class TestHU06Contador:
    "Historia de usuario 6 – El contador refleja las tareas pendientes"

    def test_contador_aumenta_al_crear(self, driver):
        login(driver, VALID_USER, VALID_PASS)
        counter_text = driver.find_element(By.ID, "counter").text
        n_before = int(counter_text.split(": ")[1])
        add_task(driver, "Tarea contador")
        counter_text = driver.find_element(By.ID, "counter").text
        n_after = int(counter_text.split(": ")[1])
        screenshot(driver, "HU06_contador_aumenta")
        assert n_after == n_before + 1

    def test_contador_disminuye_al_completar(self, driver):
        login(driver, VALID_USER, VALID_PASS)
        add_task(driver, "Para completar")
        counter_before = int(driver.find_element(By.ID, "counter").text.split(": ")[1])
        cb = driver.find_element(By.CSS_SELECTOR, "#show li input[type='checkbox']")
        cb.click()
        time.sleep(0.3)
        counter_after = int(driver.find_element(By.ID, "counter").text.split(": ")[1])
        screenshot(driver, "HU06_contador_disminuye")
        assert counter_after == counter_before - 1

    def test_contador_no_negativo(self, driver):
        login(driver, VALID_USER, VALID_PASS)
        counter_val = int(driver.find_element(By.ID, "counter").text.split(": ")[1])
        screenshot(driver, "HU06_contador_no_negativo")
        assert counter_val >= 0