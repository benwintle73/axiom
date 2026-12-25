#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "StreetTools.generated.h"
class UMaterial; class UMaterialExpression;
// what the editor's Python cannot reach by itself
UCLASS() class UStreetTools : public UBlueprintFunctionLibrary { GENERATED_BODY() public:
  UFUNCTION(BlueprintCallable, Category = "Street") static bool ConnectCoat(UMaterialExpression* Amount, UMaterialExpression* Rough);
};
