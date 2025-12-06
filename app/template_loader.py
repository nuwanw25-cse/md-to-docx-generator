"""
Template Loader Module
Loads and parses template configuration files from config/template/
"""

import os
from typing import Dict, Optional


class TemplateLoader:
    """Handles loading and parsing of template configuration files."""

    def __init__(self, template_dir: str = None):
        """
        Initialize the TemplateLoader.

        Args:
            template_dir: Path to template directory. Defaults to ../config/template/
        """
        if template_dir is None:
            # Get the directory of this script
            script_dir = os.path.dirname(os.path.abspath(__file__))
            # Go up one level and into config/template
            template_dir = os.path.join(os.path.dirname(script_dir), 'config', 'template')

        self.template_dir = template_dir
        self._templates_cache = {}
        self._load_all_templates()

    def _load_all_templates(self):
        """Load all template files from the template directory."""
        if not os.path.exists(self.template_dir):
            raise FileNotFoundError(f"Template directory not found: {self.template_dir}")

        # Find all .conf files
        conf_files = [f for f in os.listdir(self.template_dir) if f.endswith('.conf')]

        if not conf_files:
            raise FileNotFoundError(f"No template files found in {self.template_dir}")

        # Load each template file
        for conf_file in conf_files:
            file_path = os.path.join(self.template_dir, conf_file)
            template_data = self._parse_conf_file(file_path)

            # Store by template ID
            if 'id' in template_data:
                template_id = template_data['id']
                self._templates_cache[template_id] = template_data

    def _parse_conf_file(self, file_path: str) -> Dict[str, str]:
        """
        Parse a .conf file with key=value pairs.

        Args:
            file_path: Path to the .conf file

        Returns:
            Dictionary of configuration key-value pairs
        """
        config = {}

        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()

                # Skip empty lines and comments
                if not line or line.startswith('#'):
                    continue

                # Parse key=value
                if '=' in line:
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip()
                    config[key] = value

        return config

    def load_template(self, template_id: str) -> Dict[str, str]:
        """
        Load a specific template by ID.

        Args:
            template_id: The template ID to load

        Returns:
            Dictionary containing template configuration

        Raises:
            ValueError: If template ID is not found
        """
        if template_id not in self._templates_cache:
            raise ValueError(f"Template with ID '{template_id}' not found. Available templates: {list(self._templates_cache.keys())}")

        return self._templates_cache[template_id]

    def get_available_templates(self) -> Dict[str, str]:
        """
        Get all available templates with their descriptions.

        Returns:
            Dictionary mapping template IDs to descriptions
        """
        templates = {}
        for template_id, config in self._templates_cache.items():
            description = config.get('description', 'No description')
            templates[template_id] = description

        return templates

    def get_value(self, template_config: Dict[str, str], key: str, default=None, value_type=str):
        """
        Get a value from template config with type conversion.

        Args:
            template_config: Template configuration dictionary
            key: Configuration key to retrieve
            default: Default value if key not found
            value_type: Type to convert the value to (str, int, float, bool)

        Returns:
            Converted value or default
        """
        if key not in template_config:
            return default

        value = template_config[key]

        # Type conversion
        try:
            if value_type == bool:
                return value.lower() in ('true', 'yes', '1')
            elif value_type == int:
                return int(value)
            elif value_type == float:
                return float(value)
            else:
                return value
        except (ValueError, AttributeError):
            return default


# Convenience function for loading a template
def load_template(template_id: str = '1') -> Dict[str, str]:
    """
    Load a template by ID.

    Args:
        template_id: Template ID (default: '1')

    Returns:
        Template configuration dictionary
    """
    loader = TemplateLoader()
    return loader.load_template(template_id)
