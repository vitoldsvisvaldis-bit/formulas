/**
 * Main App Module
 */

import { Module } from '@nestjs/common';
import { ScadaModule } from './scada.module';

@Module({
  imports: [ScadaModule],
})
export class AppModule {}
