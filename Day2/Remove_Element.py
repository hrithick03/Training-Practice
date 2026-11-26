def removeElement(nums, val):
        k = 0
        for i in range(len(nums)):
            if nums[i] != val:
                nums[k] = nums[i]
                k += 1
        return k  
print(removeElement(nums=[12,3,4,4,23,3,12],val=3))