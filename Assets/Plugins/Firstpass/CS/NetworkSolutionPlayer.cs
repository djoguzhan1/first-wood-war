using System;

[Serializable]
public class NetworkSolutionPlayer
{
	public int id = -1;

	public NetworkSolutionPlayer(int id)
	{
		this.id = id;
	}

	public int getAllocatedId(int counter)
	{
		return counter + id * 10000;
	}

	public override string ToString()
	{
		return "ID: " + id;
	}
}
