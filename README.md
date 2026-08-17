# Configuración de Influent Danenone

Fluthin de sistema para editar las preferencias visuales de Influent Danenone: tema, color de acento, fondo, geometría del notch y política de actualizaciones.

El paquete se instala mediante `flut install JesusQuijada34/settingspanel`. Al instalarse, el gestor registra la aplicación en FreeDesktop y copia la entrada de comprobación de actualizaciones a `~/.config/autostart`.

La aplicación escribe `~/.local/state/influent-danenone/visual-preferences.conf` con guardado atómico y permisos `0600`, de modo que el OOBE y el shell compartan la misma configuración.
