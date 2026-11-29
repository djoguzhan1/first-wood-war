public static class MEArray
{
	public static T[] AddItemToArray<T>(this T[] original, T itemToAdd)
	{
		T[] array = new T[original.Length + 1];
		for (int i = 0; i < original.Length; i++)
		{
			array[i] = original[i];
		}
		array[array.Length - 1] = itemToAdd;
		return array;
	}
}
