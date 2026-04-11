#include "mercury_l1_base/mercury_l1_driver.h"

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  auto node = std::make_shared<MERCURY_L1>("mercury_l1_base_node");

  rclcpp::spin(node);
  
  rclcpp::shutdown();
  return 0;
}