import sys
import pkg_resources

# Créer un alias pour pkg_resources si nécessaire
try:
    import pkg_resources
except ImportError:
    import importlib_metadata as pkg_resources

# Ajouter le module pkg_resources au sys.modules s'il n'existe pas
if 'pkg_resources' not in sys.modules:
    try:
        import importlib_metadata as pkg_resources
        sys.modules['pkg_resources'] = pkg_resources
    except ImportError:
        pass
