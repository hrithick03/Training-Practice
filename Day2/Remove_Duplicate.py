def removeDuplicates( nums):
            n=len(nums)
            j=0
            for i in range (n):
                if nums[i]!=nums[j]:
                    j+=1
                    nums[j]=nums[i]
            return j+1

print(removeDuplicates(nums=[1,2,3,4,4,6,6,7]))