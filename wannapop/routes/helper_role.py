from flask import current_app
from flask_login import current_user
from flask_principal import identity_loaded, identity_changed, ActionNeed, RoleNeed, Permission, Identity, AnonymousIdentity
from enum import Enum

#Custom roles and actions
class Role(str, Enum):
    admin = "admin"
    moderator = "moderator"
    wanner = "wanner"

class Action(str, Enum):
    view = "list and read"
    edit = "create, update and delete"
    moderate = "block and unblock users and products"


class HelperRole:
    # Es poden protegir rutas a partir de les accions, com a routes_main.py

    # Primer es definiexen les accions que es poden fer
    edit_action_need = ActionNeed(Action.edit)
    view_action_need = ActionNeed(Action.view)
    moderate_action_need = ActionNeed(Action.moderate)
    # I després es creen els permisos a partir de les accions que 
    # es faran servir per protegir les rutes en forma d'anotacions 
    require_edit_permission = Permission(edit_action_need)
    require_view_permission = Permission(view_action_need)
    require_moderate_permission = Permission(moderate_action_need)

    # Tambe es poden protegir rutines a partir dels rols, com a routes_admin.py

    # Primer es defineixen els rols que es poden tenir
    admin_role_need = RoleNeed(Role.admin)
    moderator_role_need = RoleNeed(Role.moderator)
    wanner_role_need = RoleNeed(Role.wanner)
    # I després es creen els permisos a partir dels rols que
    # es faran servir per protegir les rutes en forma d'anotacions
    require_admin_role = Permission(admin_role_need)
    require_moderator_role = Permission(moderator_role_need)
    require_wanner_role = Permission(wanner_role_need)

    @staticmethod
    def notify_identity_changed():
        if hasattr(current_user, 'email'):
            # és un usuari de veritat
            identity = Identity(current_user.email)
        else:
            # no s'ha autenticat, és un usuari anonim sense cap privilegi
            identity = AnonymousIdentity()
        
        identity_changed.send(current_app._get_current_object(), identity = identity)


# mètode que executa automaticament flask-principal quan s'ha carregat la identitat
@identity_loaded.connect
def on_identity_loaded(sender, identity):
    identity.user = current_user
    if hasattr(current_user, 'role'):
        if current_user.role.name == Role.admin:
            # Afegim que té el rol d'admin
            identity.provides.add(HelperRole.admin_role_need)
            # i que pot fer aquestes accions
            identity.provides.add(HelperRole.view_action_need)
            identity.provides.add(HelperRole.moderate_action_need)
            identity.provides.add(HelperRole.edit_action_need)

        elif current_user.role.name == Role.moderator:
            # Afegim que té el rol de moderator
            identity.provides.add(HelperRole.moderator_role_need)
            # i que pot fer aquestes accions
            identity.provides.add(HelperRole.view_action_need)
            identity.provides.add(HelperRole.moderate_action_need)
            identity.provides.add(HelperRole.edit_action_need)

        elif current_user.role.name == Role.wanner:
            # Afegim que té el rol de wanner
            identity.provides.add(HelperRole.wanner_role_need)
            # i que pot fer aquestes accions
            identity.provides.add(HelperRole.view_action_need)
        else:
            current_app.logger.debug("Unkown role")