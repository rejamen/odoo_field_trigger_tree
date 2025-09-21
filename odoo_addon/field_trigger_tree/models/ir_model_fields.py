import logging
import requests

from odoo import fields, models

_logger = logging.getLogger(__name__)


class IrModelFields(models.Model):
    _inherit = 'ir.model.fields'

    def action_send_field_trigger_tree(self):
        """Send field trigger tree information to a FastAPI endpoint.

        This method retrieves the trigger tree information for the current field from the registry, converts it to a
        JSON serializable format, and sends it to a configured FastAPI endpoint.

        Returns:
            ir.actions.client: An action to display a notification in the Odoo UI.
        """
        self.ensure_one()
        registry = self.env.registry
        model_id = self.env[self.model_id.model]
        field = model_id._fields[self.name]

        # get TriggerTree info
        info = registry.get_field_trigger_tree(field)

        # convert to JSON serializable format
        tree_json = self._convert_to_json(info, self.model_id.model)

        # make the API call
        source_field = f"{self.model_id.model}.{self.name}"
        response = self.send_trigger_tree_to_fastapi(tree_data=tree_json, source_field=source_field)
        status = response.get('status')

        # show sticky notification
        title = 'Error' if status != 'success' else 'Success'
        message_type = 'danger' if status != 'success' else 'success'
        api_url = self._get_api_url().replace('/receive-trigger-tree', '')
        message = (
            'Failed to send data to FastAPI.' if status != 'success'
            else f"Data sent successfully. Open {api_url} and Refresh to see the data."
        )
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': title,
                'message': message,
                'type': message_type,
                'sticky': False,
            }
        }

    def _convert_to_json(self, trigger_tree, model_name):
        """Convert the TriggerTree structure to a JSON serializable format.

        Args:
            trigger_tree (TriggerTree): The TriggerTree structure to convert.
            model_name (str): The name of the model.

        Returns:
            dict: JSON serializable representation of the TriggerTree.
        """
        if hasattr(trigger_tree, 'root') and isinstance(trigger_tree, dict):
            # Convert OrderedSet to list for JSON serialization
            root_list = []
            if trigger_tree.root:
                for item in trigger_tree.root:
                    try:
                        # Force convert to string to be safe and remove model prefix
                        root_list.append(str(item).replace(f"{model_name}.", ""))
                    except Exception as e:
                        _logger.error(f"Error converting root item {item} (type: {type(item)}): {e}")
                        root_list.append(f"<unconvertible: {type(item).__name__}>")

            # Process children recursively
            children = {}
            for key, child_tree in trigger_tree.items():
                try:
                    children[str(key)] = self._convert_to_json(child_tree, model_name)
                except Exception as e:
                    _logger.error(f"Error converting child {key}: {e}")
                    children[str(key)] = f"<error: {str(e)}>"

            return {
                "root": root_list,
                "children": children
            }
        else:
            return trigger_tree

    def send_trigger_tree_to_fastapi(self, tree_data, source_field=None):
        """Send TriggerTree data to FastAPI endpoint"""
        try:
            payload = {
                "source_field": source_field,
                "trigger_tree": tree_data,
                "timestamp": fields.Datetime.now().isoformat()
            }
            url = self._get_api_url()
            response = requests.post(
                url=url,
                json=payload,
                headers={'Content-Type': 'application/json'}
            )
            if response.status_code == 200:
                _logger.info("TriggerTree data sent successfully to FastAPI: %s", response.json())
                return response.json()
            else:
                _logger.error(f"Failed to send TriggerTree data: {response.status_code}")
                return False

        except Exception as e:
            _logger.error(f"Error sending TriggerTree data: {str(e)}")
            return False

    def _get_api_url(self):
        return self.env['ir.config_parameter'].sudo().get_param('field_trigger_tree.fastapi_url')
