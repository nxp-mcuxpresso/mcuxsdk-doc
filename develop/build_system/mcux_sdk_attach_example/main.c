/* Copyright 2026 NXP
 *
 * SPDX-License-Identifier: BSD-3-Clause
 */
#include "fsl_usart.h"

int main(void)
{
    usart_config_t config;
    USART_GetDefaultConfig(&config);
    return config.enableTx ? 0 : 1;
}
