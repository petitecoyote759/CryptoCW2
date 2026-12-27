

from typing import Any
from Handlers import DBHandler





def convert_id_to_name(collection: list[dict[str, Any]], id_label: str, name_label: str):

    cached_names: dict[str, str] = {}

    for item in collection:

        id = item[id_label]
        del item[id_label]

        if id == None:
            item[name_label] = None
            continue

        if id in cached_names:
            item[name_label] = cached_names[id]
            continue

        name = DBHandler.get_user_name(id) or "USER NOT FOUND"
        cached_names[id] = name
        item[name_label] = name

    return collection

