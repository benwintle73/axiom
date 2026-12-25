#include "StreetTools.h"
#include "Materials/MaterialExpression.h"
#if WITH_EDITOR
#include "MaterialEditingLibrary.h"
#endif
bool UStreetTools::ConnectCoat(UMaterialExpression* A, UMaterialExpression* R) {
#if WITH_EDITOR
  return UMaterialEditingLibrary::ConnectMaterialProperty(A, FString(), MP_CustomData0) && UMaterialEditingLibrary::ConnectMaterialProperty(R, FString(), MP_CustomData1);
#else
  return false;
#endif
}
