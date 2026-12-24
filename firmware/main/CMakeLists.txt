idf_component_register(SRCS "main.c"
                       REQUIRES vk_core esp_driver_gpio esp_driver_ledc esp_driver_usb_serial_jtag
                                esp_adc esp_app_format esp_system freertos nvs_flash)
