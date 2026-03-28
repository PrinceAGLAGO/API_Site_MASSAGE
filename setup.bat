@echo off
echo ========================================
echo Setup du projet Massage Backend Django
echo ========================================
echo.

echo Étape 1: Installation des dépendances...
pip install -r requirements.txt
if %ERRORLEVEL% NEQ 0 (
    echo Erreur lors de l'installation des dépendances
    pause
    exit /b 1
)
echo Dépendances installées avec succès
echo.

echo Étape 2: Création des migrations...
python manage.py makemigrations massages reservations products users
if %ERRORLEVEL% NEQ 0 (
    echo Erreur lors de la création des migrations
    pause
    exit /b 1
)
echo Migrations créées avec succès
echo.

echo Étape 3: Application des migrations...
python manage.py migrate
if %ERRORLEVEL% NEQ 0 (
    echo Erreur lors de l'application des migrations
    pause
    exit /b 1
)
echo Migrations appliquées avec succès
echo.

echo Étape 4: Chargement des données initiales...
python manage.py loaddata fixtures/initial_data.json
if %ERRORLEVEL% NEQ 0 (
    echo Erreur lors du chargement des données initiales
    pause
    exit /b 1
)
echo Données initiales chargées avec succès
echo.

echo Étape 5: Création du superutilisateur...
python manage.py createsuperuser --noinput --username admin --email admin@example.com
if %ERRORLEVEL% NEQ 0 (
    echo Note: Le superutilisateur existe peut-être déjà
) else (
    echo Superutilisateur créé avec succès (username: admin, password: admin123)
)
echo.

echo ========================================
echo Setup terminé avec succès!
echo ========================================
echo.
echo Identifiants par défaut:
echo - Admin: admin / admin123
echo - URL Admin: http://127.0.0.1:8000/admin/
echo - API: http://127.0.0.1:8000/api/
echo.
echo Démarrage du serveur de développement...
python manage.py runserver
