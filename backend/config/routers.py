class CatalogRouter:

    def db_for_read(self, model, **hints):
        if model._meta.app_label == "catalog":
            return "catalog"
        return None

    def db_for_write(self, model, **hints):
        if model._meta.app_label == "catalog":
            return "catalog"
        return None

    def allow_relation(self, obj1, obj2, **hints):
        if (
            obj1._meta.app_label == "catalog"
            or obj2._meta.app_label == "catalog"
        ):
            return obj1._state.db == obj2._state.db
        return None

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        if db == "catalog" or app_label == "catalog":
            return False
        return None


class SourcesRouter:

    def db_for_read(self, model, **hints):
        if model._meta.app_label == "sources":
            return "sources"
        return None

    def db_for_write(self, model, **hints):
        return None

    def allow_relation(self, obj1, obj2, **hints):
        if (
            obj1._meta.app_label == "sources"
            or obj2._meta.app_label == "sources"
        ):
            return obj1._state.db == obj2._state.db
        return None

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        if db == "sources" or app_label == "sources":
            return False
        return None