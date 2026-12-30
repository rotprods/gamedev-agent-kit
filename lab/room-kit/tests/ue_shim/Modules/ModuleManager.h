#pragma once
#include "CoreMinimal.h"
class FDefaultModuleImpl {};
#define IMPLEMENT_MODULE(Class, Name) extern "C" void* InitializeModule_##Name() { static Class Module; return &Module; }
