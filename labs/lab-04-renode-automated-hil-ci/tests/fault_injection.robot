*** Settings ***
Suite Setup                   Setup
Suite Teardown                Teardown
Test Setup                    Reset Emulation
Resource                      ${RENODEKEYWORDS}

*** Variables ***
${RESC}                       ${CURDIR}/../sim/sensor_node.resc
${UART}                       sysbus.usart2

*** Test Cases ***
Should Boot And Emit Deterministic Fusion Telemetry
    Execute Command           include @${RESC}
    Create Terminal Tester    ${UART}    timeout=5
    Start Emulation
    Wait For Line On Uart     [FUSION] t=
