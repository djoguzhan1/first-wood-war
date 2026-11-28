using System;

[Serializable]
public class TestUnitRunItem
{
	public int branch;

	public int index;

	public override string ToString()
	{
		return (branch != -1 || index != -1) ? (branch + "-" + index) : string.Empty;
	}
}
