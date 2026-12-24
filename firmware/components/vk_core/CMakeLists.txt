# Hardware-free node logic, shared with the host tests in ../../test. MIT.
idf_component_register(SRCS "src/vk_coil.c" "src/vk_frame.c" "src/vk_node.c" "src/vk_rules.c" "src/vk_switch.c"
                       INCLUDE_DIRS "include")
